from django.db import models
from django.contrib.auth.models import User # Django의 기본 사용자 모델
from django.db.models import Sum
from decimal import Decimal, ROUND_HALF_UP


def normalize_probability_to_five(value):
    """Clamp a probability to 0..100 and round it to the nearest 5%."""
    if value is None or value == '':
        return None
    decimal_value = Decimal(str(value))
    rounded = int((decimal_value / Decimal('5')).quantize(Decimal('1'), rounding=ROUND_HALF_UP) * 5)
    return max(0, min(100, rounded))

# 고객 카테고리 모델
class CustomerCategory(models.Model):
    name = models.CharField(max_length=100, verbose_name="카테고리명")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="생성자")
    parent = models.ForeignKey('self', on_delete=models.CASCADE, null=True, blank=True, related_name='children', verbose_name="상위 카테고리")
    color = models.CharField(max_length=7, default="#007bff", verbose_name="색상 코드", help_text="HEX 색상 코드 (예: #007bff)")
    description = models.TextField(blank=True, null=True, verbose_name="설명")
    order = models.IntegerField(default=0, verbose_name="정렬 순서")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        if self.parent:
            return f"{self.parent.name} > {self.name}"
        return self.name
    
    def get_full_path(self):
        """전체 경로 반환 (상위 > 하위)"""
        if self.parent:
            return f"{self.parent.name} > {self.name}"
        return self.name
    
    def is_parent(self):
        """상위 카테고리인지 확인"""
        return self.children.exists()

    class Meta:
        verbose_name = "고객 카테고리"
        verbose_name_plural = "고객 카테고리 목록"
        ordering = ['order', 'name']
        unique_together = ['user', 'name', 'parent']

# 사용자 소속 회사 (UserCompany) 모델 - 직원들의 소속 회사
class UserCompany(models.Model):
    name = models.CharField(max_length=100, unique=True, verbose_name="회사명")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "사용자 소속 회사"
        verbose_name_plural = "사용자 소속 회사 목록"
        ordering = ['name']

# 업체/학교 (Company) 모델 - 고객사
class Company(models.Model):
    name = models.CharField(max_length=200, unique=True, verbose_name="업체/학교명")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, verbose_name="생성자")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "업체/학교"
        verbose_name_plural = "업체/학교 목록"
        ordering = ['name']

# 부서/연구실 (Department) 모델
class Department(models.Model):
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='departments', verbose_name="업체/학교")
    name = models.CharField(max_length=100, verbose_name="부서/연구실명")
    category = models.ForeignKey('CustomerCategory', on_delete=models.SET_NULL, null=True, blank=True, verbose_name="카테고리", help_text="부서 분류 카테고리")
    address = models.TextField(blank=True, verbose_name="계정 주소")
    notes = models.TextField(blank=True, verbose_name="계정 메모")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, verbose_name="생성자")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "부서/연구실"
        verbose_name_plural = "부서/연구실 목록"
        unique_together = ['company', 'name']
        ordering = ['company__name', 'name']

class DepartmentMemo(models.Model):
    """부서/연구실 메모 (캘린더 표시용)"""
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='memos', verbose_name="부서/연구실")
    content = models.TextField(verbose_name="메모 내용")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="작성자")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="작성일시")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일시")

    class Meta:
        db_table = 'department_memo'
        verbose_name = "부서 메모"
        verbose_name_plural = "부서 메모 목록"
        ordering = ['-updated_at']

    def __str__(self):
        return f"{self.department.name} 메모 ({self.updated_at.strftime('%Y-%m-%d')})"


class AccountCleanupAuditLog(models.Model):
    """부서/담당자 정리 실행 감사 로그."""

    ACTION_DEPARTMENT_MERGE = 'department_merge'
    ACTION_CONTACT_MERGE = 'contact_merge'
    ACTION_CONTACT_ACCOUNT_ASSIGN = 'contact_account_assign'
    ACTION_CHOICES = [
        (ACTION_DEPARTMENT_MERGE, '부서/연구실 계정 병합'),
        (ACTION_CONTACT_MERGE, '담당자 병합'),
        (ACTION_CONTACT_ACCOUNT_ASSIGN, '미지정 담당자 계정 지정'),
    ]

    MODE_DRY_RUN = 'dry_run'
    MODE_EXECUTE = 'execute'
    MODE_CHOICES = [
        (MODE_DRY_RUN, 'Dry-run'),
        (MODE_EXECUTE, 'Execute'),
    ]

    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='account_cleanup_audit_logs',
        verbose_name="실행자",
    )
    action_type = models.CharField(max_length=32, choices=ACTION_CHOICES, verbose_name="정리 유형")
    mode = models.CharField(max_length=16, choices=MODE_CHOICES, default=MODE_DRY_RUN, verbose_name="실행 모드")
    source_department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
        verbose_name="원본 부서/연구실",
    )
    target_department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
        verbose_name="대상 부서/연구실",
    )
    source_followup = models.ForeignKey(
        'FollowUp',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
        verbose_name="원본 담당자",
    )
    target_followup = models.ForeignKey(
        'FollowUp',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
        verbose_name="대상 담당자",
    )
    confirmation_text = models.CharField(max_length=255, blank=True, verbose_name="확인 문구")
    before_snapshot = models.JSONField(default=dict, blank=True, verbose_name="실행 전 스냅샷")
    after_snapshot = models.JSONField(default=dict, blank=True, verbose_name="실행 후 스냅샷")
    result = models.JSONField(default=dict, blank=True, verbose_name="실행 결과")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일시")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일시")

    def __str__(self):
        return f"{self.get_action_type_display()} {self.mode} #{self.id}"

    class Meta:
        verbose_name = "계정 정리 감사 로그"
        verbose_name_plural = "계정 정리 감사 로그"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['action_type', 'mode', '-created_at'], name='acct_cleanup_action_idx'),
            models.Index(fields=['source_department', 'target_department'], name='acct_cleanup_dept_idx'),
            models.Index(fields=['source_followup', 'target_followup'], name='acct_cleanup_contact_idx'),
        ]


class AccountCleanupDecision(models.Model):
    """사용자가 정리 후보를 보류하거나 제외한 판단 기록."""

    CANDIDATE_DUPLICATE_ACCOUNT = 'duplicate_account'
    CANDIDATE_DUPLICATE_CONTACT = 'duplicate_contact'
    CANDIDATE_UNASSIGNED_DEPARTMENT = 'unassigned_department'
    CANDIDATE_UNASSIGNED_COMPANY = 'unassigned_company'
    CANDIDATE_TYPE_CHOICES = [
        (CANDIDATE_DUPLICATE_ACCOUNT, '계정명 유사 후보'),
        (CANDIDATE_DUPLICATE_CONTACT, '담당자 중복 후보'),
        (CANDIDATE_UNASSIGNED_DEPARTMENT, '부서 미지정 담당자'),
        (CANDIDATE_UNASSIGNED_COMPANY, '업체 미지정 담당자'),
    ]

    DECISION_HOLD = 'hold'
    DECISION_DISMISSED = 'dismissed'
    DECISION_CHOICES = [
        (DECISION_HOLD, '보류'),
        (DECISION_DISMISSED, '제외'),
    ]

    candidate_key = models.CharField(max_length=255, unique=True, verbose_name="후보 키")
    candidate_type = models.CharField(max_length=40, choices=CANDIDATE_TYPE_CHOICES, verbose_name="후보 유형")
    decision = models.CharField(max_length=20, choices=DECISION_CHOICES, verbose_name="판단")
    label = models.CharField(max_length=255, blank=True, verbose_name="후보 표시명")
    reason = models.TextField(blank=True, verbose_name="사유")
    source_department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
        verbose_name="원본 부서/연구실",
    )
    target_department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
        verbose_name="대상 부서/연구실",
    )
    source_followup = models.ForeignKey(
        'FollowUp',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
        verbose_name="원본 담당자",
    )
    target_followup = models.ForeignKey(
        'FollowUp',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='+',
        verbose_name="대상 담당자",
    )
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_account_cleanup_decisions',
        verbose_name="생성자",
    )
    updated_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='updated_account_cleanup_decisions',
        verbose_name="수정자",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일시")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일시")

    def __str__(self):
        return f"{self.get_candidate_type_display()} {self.get_decision_display()} #{self.id}"

    class Meta:
        verbose_name = "계정 정리 후보 판단"
        verbose_name_plural = "계정 정리 후보 판단"
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['candidate_type', 'decision', '-updated_at'], name='acct_cleanup_decision_idx'),
            models.Index(fields=['source_department', 'target_department'], name='acct_cleanup_dec_dept_idx'),
            models.Index(fields=['source_followup', 'target_followup'], name='acct_cleanup_dec_contact_idx'),
        ]


# 사용자 프로필 (UserProfile) 모델 - 권한 관리
class UserProfile(models.Model):
    ROLE_CHOICES = [
        ('admin', 'Admin (최고권한자)'),
        ('manager', 'Manager (뷰어)'),
        ('salesman', 'SalesMan (실무자)'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, verbose_name="사용자")
    company = models.ForeignKey(UserCompany, on_delete=models.CASCADE, null=True, blank=True, verbose_name="소속 회사")
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='salesman', verbose_name="권한")
    can_download_excel = models.BooleanField(default=False, verbose_name="엑셀 다운로드 권한")
    
    # AI 기능 사용 권한
    can_use_ai = models.BooleanField(default=False, verbose_name="AI 기능 사용 권한", 
                                      help_text="AI 이메일 생성, 고객 분석, 자동 요약 등 GPT 기능 사용 가능 여부")
    
    # Gmail 연동 정보
    gmail_token = models.JSONField(null=True, blank=True, verbose_name="Gmail OAuth 토큰", help_text="암호화된 토큰 저장")
    gmail_email = models.EmailField(blank=True, verbose_name="연결된 Gmail 주소")
    gmail_connected_at = models.DateTimeField(null=True, blank=True, verbose_name="Gmail 연결 일시")
    gmail_last_sync_at = models.DateTimeField(null=True, blank=True, verbose_name="마지막 동기화 일시")
    
    # IMAP/SMTP 연동 정보 (커스텀 도메인 지원)
    EMAIL_PROVIDER_CHOICES = [
        ('gmail', 'Gmail'),
        ('outlook', 'Outlook/Office365'),
        ('imap', 'Custom IMAP/SMTP'),
    ]
    email_provider = models.CharField(max_length=20, choices=EMAIL_PROVIDER_CHOICES, default='gmail', verbose_name="이메일 제공업체")
    imap_email = models.EmailField(blank=True, verbose_name="IMAP 이메일 주소")
    imap_host = models.CharField(max_length=255, blank=True, verbose_name="IMAP 서버", help_text="예: imap.gmail.com")
    imap_port = models.IntegerField(default=993, verbose_name="IMAP 포트")
    imap_username = models.CharField(max_length=255, blank=True, verbose_name="IMAP 사용자명")
    imap_password = models.CharField(max_length=255, blank=True, verbose_name="IMAP 비밀번호", help_text="암호화 저장")
    imap_use_ssl = models.BooleanField(default=True, verbose_name="IMAP SSL 사용")
    
    smtp_host = models.CharField(max_length=255, blank=True, verbose_name="SMTP 서버", help_text="예: smtp.gmail.com")
    smtp_port = models.IntegerField(default=587, verbose_name="SMTP 포트")
    smtp_username = models.CharField(max_length=255, blank=True, verbose_name="SMTP 사용자명")
    smtp_password = models.CharField(max_length=255, blank=True, verbose_name="SMTP 비밀번호", help_text="암호화 저장")
    smtp_use_tls = models.BooleanField(default=True, verbose_name="SMTP TLS 사용")
    
    imap_connected_at = models.DateTimeField(null=True, blank=True, verbose_name="IMAP 연결 일시")
    imap_last_sync_at = models.DateTimeField(null=True, blank=True, verbose_name="IMAP 마지막 동기화 일시")
    
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, 
                                   related_name='created_users', verbose_name="계정 생성자")
    # 위임: 시스템을 쓰지 않는 동료의 고객·일정·기록을 이 사용자가 대신 보고 고친다(주인은 그대로).
    delegated_users = models.ManyToManyField(
        User, blank=True, related_name='delegate_profiles', verbose_name="대신 관리하는 사용자",
        help_text="여기 고른 사용자의 데이터를 이 사용자가 보고 수정할 수 있습니다(데이터 주인은 바뀌지 않음).",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")
    
    def __str__(self):
        return f"{self.user.username} ({self.get_role_display()})"

    def delegated_user_ids(self):
        """대신 관리하는 사용자 id 집합(요청 한 번 안에서는 캐시)."""
        cached = getattr(self, '_delegated_ids_cache', None)
        if cached is None:
            cached = set(self.delegated_users.values_list('id', flat=True)) if self.pk else set()
            self._delegated_ids_cache = cached
        return cached
    
    def is_admin(self):
        return self.role == 'admin'
    
    def is_manager(self):
        return self.role == 'manager'
    
    def is_salesman(self):
        return self.role == 'salesman'
    
    def can_view_all_users(self):
        """모든 사용자 데이터를 볼 수 있는지 확인"""
        return self.role in ['admin', 'manager']
    
    def can_excel_download(self):
        """엑셀 다운로드가 가능한지 확인 (관리자는 항상 가능, 다른 사용자는 개별 권한)"""
        return self.role == 'admin' or self.can_download_excel
    
    def can_create_users(self):
        """사용자를 생성할 수 있는지 확인"""
        return self.role == 'admin'
    
    def can_edit_user(self, target_user):
        """특정 사용자를 편집할 수 있는지 확인"""
        if self.role == 'admin':
            return True
        return self.user == target_user
    
    class Meta:
        verbose_name = "사용자 프로필"
        verbose_name_plural = "사용자 프로필 목록"
        ordering = ['role', 'user__username']

# 팔로우업 (FollowUp) 모델
class FollowUp(models.Model):
    STATUS_CHOICES = [
        ('active', '진행중'),
        ('completed', '완료'),
        ('paused', '일시중지'),
    ]
    PRIORITY_CHOICES = [
        ('urgent', '긴급'),
        ('followup', '팔로업'),
        ('scheduled', '예정'),
        ('long_term', '장기'),
    ]
    
    CUSTOMER_GRADE_CHOICES = [
        ('VIP', 'VIP (최우수 고객)'),
        ('A', 'A (우수 고객)'),
        ('B', 'B (일반 고객)'),
        ('C', 'C (잠재 고객)'),
        ('D', 'D (저관심 고객)'),
    ]

    CONTACT_ROLE_PI = 'pi'
    CONTACT_ROLE_PRACTITIONER = 'practitioner'
    CONTACT_ROLE_PURCHASING = 'purchasing'
    CONTACT_ROLE_TAX_INVOICE = 'tax_invoice'
    CONTACT_ROLE_CHOICES = [
        (CONTACT_ROLE_PI, 'PI'),
        (CONTACT_ROLE_PRACTITIONER, '실무자'),
        (CONTACT_ROLE_PURCHASING, '구매/행정 담당자'),
        (CONTACT_ROLE_TAX_INVOICE, '세금계산서 담당자'),
    ]

    PIPELINE_STAGE_CHOICES = [
        ('potential', '잠재'),
        ('contact', '접촉/미팅'),
        ('quote', '견적 제출'),
        ('negotiation', '협상'),
        ('won', '수주'),
        ('lost', '실주'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="담당자")
    user_company = models.ForeignKey(UserCompany, on_delete=models.CASCADE, null=True, blank=True, verbose_name="담당자 소속 회사")
    customer_name = models.CharField(max_length=100, blank=True, null=True, verbose_name="고객명")
    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='followup_companies', verbose_name="업체/학교명")
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='followup_departments', verbose_name="부서/연구실명")
    manager = models.CharField(max_length=100, blank=True, null=True, verbose_name="책임자")
    contact_role = models.CharField(max_length=20, choices=CONTACT_ROLE_CHOICES, default=CONTACT_ROLE_PRACTITIONER, verbose_name="담당자 역할")
    phone_number = models.CharField(max_length=20, blank=True, null=True, verbose_name="핸드폰 번호")
    email = models.EmailField(blank=True, null=True, verbose_name="메일 주소")
    address = models.TextField(blank=True, null=True, verbose_name="상세주소")
    notes = models.TextField(blank=True, null=True, verbose_name="상세 내용")
    is_active = models.BooleanField(default=True, verbose_name="활성 담당자")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name="상태")
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='scheduled', verbose_name="우선순위")
    pipeline_stage = models.CharField(
        max_length=20, choices=PIPELINE_STAGE_CHOICES, default='potential',
        verbose_name="파이프라인 단계",
        help_text="영업 파이프라인 단계 (칸반 보드용)"
    )
    pipeline_manually_set = models.BooleanField(
        default=False,
        verbose_name="파이프라인 수동 설정",
        help_text="True이면 자동 동기화에서 이 카드의 단계를 변경하지 않음"
    )
    pipeline_hidden = models.BooleanField(
        default=False,
        verbose_name="파이프라인 숨김",
        help_text="True이면 파이프라인 보드에서 카드를 숨김(데이터는 보존, 복원 가능)"
    )
    pipeline_probability_override = models.PositiveSmallIntegerField(
        null=True, blank=True,
        verbose_name="파이프라인 확률 수동 입력",
        help_text="설정하면 견적/일정 기반 자동 계산 확률보다 우선 적용됨(0~100)",
    )

    # AI 기반 고객 등급 시스템
    customer_grade = models.CharField(
        max_length=10, 
        choices=CUSTOMER_GRADE_CHOICES, 
        default='C', 
        verbose_name="고객 등급",
        help_text="AI가 자동 산정하는 고객 등급 (VIP/A/B/C/D)"
    )
    ai_score = models.IntegerField(
        default=50,
        verbose_name="AI 점수",
        help_text="0-100점, 거래 실적/수주율/응답성 등 종합 평가"
    )
    grade_metrics = models.JSONField(
        default=dict,
        verbose_name="등급 산정 기준",
        help_text="등급이 어떻게 계산되었는지 저장 (투명성)"
    )
    last_grade_updated = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="등급 갱신일",
        help_text="마지막으로 AI 등급이 계산된 시점"
    )
    
    # AI 등급 상세 정보 (새로운 AI 시스템용)
    ai_grade_score = models.IntegerField(
        null=True,
        blank=True,
        verbose_name="AI 등급 점수",
        help_text="GPT 기반 등급 점수 (0-100)"
    )
    ai_grade_reasoning = models.TextField(
        null=True,
        blank=True,
        verbose_name="AI 등급 평가 근거",
        help_text="GPT가 생성한 등급 평가 근거"
    )
    ai_grade_updated_at = models.DateTimeField(
        null=True,
        blank=True,
        verbose_name="AI 등급 갱신일",
        help_text="GPT 기반 등급이 마지막으로 업데이트된 시점"
    )
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        display_name = self.customer_name or "고객명 미정"
        company_name = self.company.name if self.company else "업체명 미정"
        return f"{display_name} ({company_name}) - {self.user.username}"
    
    def calculate_customer_grade(self):
        """
        AI 기반 고객 등급 자동 산정
        펀넬 데이터, 거래 실적, 활동 이력을 종합하여 계산
        """
        from datetime import datetime, timedelta
        from django.db.models import Sum, Count, Avg, Q
        from decimal import Decimal
        
        metrics = {
            'total_revenue': 0,  # 총 매출액
            'won_count': 0,  # 수주 건수
            'lost_count': 0,  # 실주 건수
            'win_rate': 0,  # 수주율 (%)
            'avg_deal_size': 0,  # 평균 거래액
            'total_quotes': 0,  # 총 견적 수
            'total_meetings': 0,  # 총 미팅 수
            'avg_response_time': 0,  # 평균 응답 시간
            'recent_activity': 0,  # 최근 활동 점수
            'growth_rate': 0,  # 성장률
        }
        
        score = 0
        
        # 1. 펀넬 데이터 분석 (OpportunityTracking)
        opportunities = self.opportunities.all()
        won_opps = opportunities.filter(current_stage='won')
        lost_opps = opportunities.filter(current_stage__in=['lost', 'quote_lost'])
        
        if opportunities.exists():
            metrics['won_count'] = won_opps.count()
            metrics['lost_count'] = lost_opps.count()
            
            total_opps = metrics['won_count'] + metrics['lost_count']
            if total_opps > 0:
                metrics['win_rate'] = round((metrics['won_count'] / total_opps) * 100, 1)
            
            # 실제 매출 합계
            total_revenue = won_opps.aggregate(
                total=Sum('actual_revenue')
            )['total'] or 0
            metrics['total_revenue'] = float(total_revenue)
            
            if metrics['won_count'] > 0:
                metrics['avg_deal_size'] = metrics['total_revenue'] / metrics['won_count']
            
            # 평균 응답 시간
            avg_response = opportunities.aggregate(
                avg=Avg('avg_response_time_hours')
            )['avg']
            if avg_response:
                metrics['avg_response_time'] = float(avg_response)
            
            # 견적 및 미팅 수
            metrics['total_quotes'] = opportunities.aggregate(
                total=Sum('total_quotes_sent')
            )['total'] or 0
            metrics['total_meetings'] = opportunities.aggregate(
                total=Sum('total_meetings')
            )['total'] or 0
        
        # 2. 최근 3개월 활동 분석
        three_months_ago = datetime.now().date() - timedelta(days=90)
        recent_schedules = self.schedules.filter(
            visit_date__gte=three_months_ago,
            status='completed'
        ).count()
        metrics['recent_activity'] = recent_schedules
        
        # 3. 성장률 계산 (최근 3개월 vs 이전 3개월)
        six_months_ago = datetime.now().date() - timedelta(days=180)
        
        recent_revenue = won_opps.filter(
            won_date__gte=three_months_ago
        ).aggregate(total=Sum('actual_revenue'))['total'] or 0
        
        old_revenue = won_opps.filter(
            won_date__gte=six_months_ago,
            won_date__lt=three_months_ago
        ).aggregate(total=Sum('actual_revenue'))['total'] or 0
        
        if old_revenue > 0:
            metrics['growth_rate'] = round(((float(recent_revenue) - float(old_revenue)) / float(old_revenue)) * 100, 1)
        elif recent_revenue > 0:
            metrics['growth_rate'] = 100  # 신규 고객
        
        # 4. AI 점수 계산 (0-100점)
        
        # 매출액 점수 (0-30점)
        if metrics['total_revenue'] >= 100000000:  # 1억 이상
            score += 30
        elif metrics['total_revenue'] >= 50000000:  # 5천만 이상
            score += 25
        elif metrics['total_revenue'] >= 10000000:  # 1천만 이상
            score += 20
        elif metrics['total_revenue'] >= 5000000:  # 500만 이상
            score += 15
        elif metrics['total_revenue'] > 0:
            score += 10
        
        # 수주율 점수 (0-25점)
        if metrics['win_rate'] >= 70:
            score += 25
        elif metrics['win_rate'] >= 50:
            score += 20
        elif metrics['win_rate'] >= 30:
            score += 15
        elif metrics['win_rate'] > 0:
            score += 10
        
        # 최근 활동 점수 (0-20점)
        if metrics['recent_activity'] >= 10:
            score += 20
        elif metrics['recent_activity'] >= 5:
            score += 15
        elif metrics['recent_activity'] >= 3:
            score += 10
        elif metrics['recent_activity'] > 0:
            score += 5
        
        # 성장률 점수 (0-15점)
        if metrics['growth_rate'] >= 50:
            score += 15
        elif metrics['growth_rate'] >= 20:
            score += 12
        elif metrics['growth_rate'] >= 0:
            score += 8
        elif metrics['growth_rate'] >= -20:
            score += 4
        
        # 거래 빈도 점수 (0-10점)
        if metrics['won_count'] >= 10:
            score += 10
        elif metrics['won_count'] >= 5:
            score += 8
        elif metrics['won_count'] >= 3:
            score += 6
        elif metrics['won_count'] > 0:
            score += 4
        
        # 5. 등급 산정
        if score >= 80:
            grade = 'VIP'
        elif score >= 65:
            grade = 'A'
        elif score >= 45:
            grade = 'B'
        elif score >= 25:
            grade = 'C'
        else:
            grade = 'D'
        
        # 6. 저장
        from django.utils import timezone
        self.ai_score = score
        self.customer_grade = grade
        self.grade_metrics = metrics
        self.last_grade_updated = timezone.now()
        self.save(update_fields=['ai_score', 'customer_grade', 'grade_metrics', 'last_grade_updated'])
        
        return {
            'grade': grade,
            'score': score,
            'metrics': metrics
        }
    
    def get_grade_badge_color(self):
        """등급별 뱃지 색상 반환"""
        colors = {
            'VIP': '#FFD700',  # 금색
            'A': '#C0C0C0',    # 은색
            'B': '#CD7F32',    # 동색
            'C': '#4A90E2',    # 파랑
            'D': '#95A5A6',    # 회색
        }
        return colors.get(self.customer_grade, '#95A5A6')
    
    def get_priority_score(self):
        """
        우선순위 점수 계산 (종합 점수용)
        긴급: 30점, 팔로업: 20점, 예정: 10점
        """
        priority_scores = {
            'urgent': 30,
            'followup': 20,
            'scheduled': 10,
        }
        return priority_scores.get(self.priority, 0)
    
    def get_combined_score(self):
        """
        고객 등급(AI 점수)과 우선순위를 결합한 종합 점수
        - AI 점수 (0-100점): 70% 가중치
        - 우선순위 점수 (0-30점): 30% 가중치
        최종 점수: 0-100점
        """
        ai_component = self.ai_score * 0.7  # AI 점수의 70%
        priority_component = self.get_priority_score()  # 우선순위 점수 (최대 30점)
        
        total_score = ai_component + priority_component
        return round(min(100, total_score), 1)
    
    def get_priority_level(self):
        """
        종합 점수 기반 우선순위 레벨
        """
        score = self.get_combined_score()
        
        if score >= 85:
            return {
                'level': 'critical',
                'label': '최우선',
                'color': '#dc3545',  # 빨강
                'icon': '🔥',
                'action': '즉시 대응'
            }
        elif score >= 70:
            return {
                'level': 'high',
                'label': '높음',
                'color': '#fd7e14',  # 주황
                'icon': '⚡',
                'action': '24시간 내'
            }
        elif score >= 50:
            return {
                'level': 'medium',
                'label': '중간',
                'color': '#ffc107',  # 노랑
                'icon': '⭐',
                'action': '주간 관리'
            }
        elif score >= 30:
            return {
                'level': 'low',
                'label': '낮음',
                'color': '#28a745',  # 초록
                'icon': '📋',
                'action': '월간 관리'
            }
        else:
            return {
                'level': 'minimal',
                'label': '최소',
                'color': '#6c757d',  # 회색
                'icon': '📌',
                'action': '분기 관리'
            }

    class Meta:
        verbose_name = "팔로우업"
        verbose_name_plural = "팔로우업 목록"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at'], name='follow_user_created_idx'),
            models.Index(fields=['user', '-updated_at', '-created_at'], name='follow_user_updated_idx'),
            models.Index(fields=['user', 'pipeline_stage'], name='follow_user_stage_idx'),
            models.Index(fields=['user', 'department'], name='follow_user_dept_idx'),
        ]

# 일정 (Schedule) 모델
class Schedule(models.Model):
    STATUS_CHOICES = [
        ('scheduled', '예정됨'),
        ('completed', '완료됨'),
        ('cancelled', '취소됨'),
    ]
    
    ACTIVITY_TYPE_CHOICES = [
        ('customer_meeting', '고객 미팅'),
        ('quote', '견적 제출'),
        ('delivery', '납품 일정'),
        ('service', '서비스'),
    ]

    DELIVERY_PAYMENT_TYPE_NORMAL = 'normal'
    DELIVERY_PAYMENT_TYPE_PREPAYMENT = 'prepayment_deduction'
    DELIVERY_PAYMENT_TYPE_CHOICES = [
        (DELIVERY_PAYMENT_TYPE_NORMAL, '일반 납품'),
        (DELIVERY_PAYMENT_TYPE_PREPAYMENT, '선결제 차감 납품'),
    ]
    DELIVERY_PAYMENT_STATUS_NORMAL = 'normal'
    DELIVERY_PAYMENT_STATUS_PREPAYMENT = 'prepayment_deduction'
    DELIVERY_PAYMENT_STATUS_NEEDS_REVIEW = 'needs_review'
    DELIVERY_PAYMENT_STATUS_SETTLED = 'settled'
    DELIVERY_PAYMENT_STATUS_CANCELLED_RETURNED = 'cancelled_returned'
    DELIVERY_PAYMENT_STATUS_CHOICES = [
        (DELIVERY_PAYMENT_STATUS_NORMAL, '일반 납품'),
        (DELIVERY_PAYMENT_STATUS_PREPAYMENT, '선결제 차감 납품'),
        (DELIVERY_PAYMENT_STATUS_NEEDS_REVIEW, '결제 확인 필요'),
        (DELIVERY_PAYMENT_STATUS_SETTLED, '정산 완료'),
        (DELIVERY_PAYMENT_STATUS_CANCELLED_RETURNED, '취소/반품'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="담당자")
    company = models.ForeignKey(UserCompany, on_delete=models.CASCADE, null=True, blank=True, verbose_name="소속 회사")
    followup = models.ForeignKey(FollowUp, on_delete=models.CASCADE, related_name='schedules', verbose_name="관련 팔로우업", blank=True, null=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, related_name='schedules', verbose_name="관련 부서/연구실", blank=True, null=True)
    opportunity = models.ForeignKey('OpportunityTracking', on_delete=models.SET_NULL, null=True, blank=True, related_name='schedules', verbose_name="영업 기회")
    visit_date = models.DateField(verbose_name="방문 날짜")
    visit_time = models.TimeField(verbose_name="방문 시간")
    location = models.CharField(max_length=200, blank=True, null=True, verbose_name="장소")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='scheduled', verbose_name="상태")
    activity_type = models.CharField(max_length=50, choices=ACTIVITY_TYPE_CHOICES, default='customer_meeting', verbose_name="일정 유형")
    notes = models.TextField(blank=True, null=True, verbose_name="메모")
    quote_extra_notes = models.TextField(blank=True, null=True, verbose_name="견적 기타사항")
    
    # 견적 관련 필드 (펀넬 시스템 연동)
    expected_revenue = models.DecimalField(max_digits=15, decimal_places=0, null=True, blank=True, verbose_name="예상 매출액", help_text="예상되는 거래 금액")
    probability = models.IntegerField(null=True, blank=True, verbose_name="성공 확률 (%)", help_text="0-100 사이의 값")
    expected_close_date = models.DateField(null=True, blank=True, verbose_name="예상 계약일", help_text="계약이 예상되는 날짜")
    purchase_confirmed = models.BooleanField(default=False, verbose_name="구매 확정", help_text="구매가 확정된 경우 체크 (클로징 단계로 전환)")
    
    # 선결제 관련 필드
    use_prepayment = models.BooleanField(default=False, verbose_name="선결제 사용", help_text="선결제 잔액에서 차감하는 경우 체크")
    prepayment = models.ForeignKey('Prepayment', on_delete=models.SET_NULL, null=True, blank=True, related_name='used_schedules', verbose_name="사용한 선결제")
    prepayment_amount = models.DecimalField(max_digits=15, decimal_places=0, null=True, blank=True, verbose_name="선결제 사용 금액", help_text="선결제에서 차감된 금액")
    delivery_payment_type = models.CharField(
        max_length=32,
        choices=DELIVERY_PAYMENT_TYPE_CHOICES,
        default=DELIVERY_PAYMENT_TYPE_NORMAL,
        verbose_name="납품 결제 구분",
        help_text="납품 일정의 결제 구분입니다. 선결제 차감은 구조화된 선결제 사용 내역으로만 확정합니다.",
    )
    delivery_payment_status = models.CharField(
        max_length=32,
        choices=DELIVERY_PAYMENT_STATUS_CHOICES,
        default=DELIVERY_PAYMENT_STATUS_NORMAL,
        verbose_name="납품 결제 상태",
        help_text="납품 일정의 결제 처리 상태입니다. 리포트, 엑셀, AI 답변이 이 구조화 필드를 우선 참조합니다.",
    )

    # 부가세 모드
    VAT_MODE_CHOICES = [
        ('excluded', '부가세 별도'),
        ('included', '부가세 포함'),
        ('none', '부가세 없음 / 0원'),
    ]
    vat_mode = models.CharField(
        max_length=20,
        choices=VAT_MODE_CHOICES,
        default='excluded',
        verbose_name="부가세 모드",
        help_text="부가세 별도: 공급가+VAT10%, 부가세 포함: 입력금액에 VAT포함, 부가세 없음: VAT=0",
    )

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        target = (
            self.followup.customer_name
            if self.followup and self.followup.customer_name
            else self.followup.manager
            if self.followup and self.followup.manager
            else self.department.name
            if self.department
            else "고객/부서 미정"
        )
        return f"{target} 방문 - {self.visit_date} {self.visit_time}"

    def save(self, *args, **kwargs):
        self.probability = normalize_probability_to_five(self.probability)
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = "일정"
        verbose_name_plural = "일정 목록"
        ordering = ['visit_date', 'visit_time']
        indexes = [
            models.Index(fields=['user', 'visit_date'], name='sched_user_visit_idx'),
            models.Index(fields=['user', 'activity_type', 'status', 'visit_date'], name='sched_user_act_stat_date_idx'),
            models.Index(fields=['visit_date', 'activity_type', 'status'], name='sched_date_act_stat_idx'),
            models.Index(fields=['followup', 'activity_type'], name='sched_follow_act_idx'),
            models.Index(fields=['followup', 'status', 'visit_date', 'visit_time'], name='sched_follow_status_date_idx'),
            models.Index(fields=['department', 'activity_type'], name='sched_dept_act_idx'),
            models.Index(fields=['department', 'status', 'visit_date'], name='sched_dept_status_date_idx'),
        ]


class ScheduleQuoteGroupNote(models.Model):
    schedule = models.ForeignKey(
        Schedule,
        on_delete=models.CASCADE,
        related_name='quote_group_notes',
        verbose_name="일정",
    )
    quote_group = models.CharField(max_length=100, blank=True, default='', verbose_name="견적서 구분")
    notes = models.TextField(blank=True, default='', verbose_name="견적 기타사항")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        label = self.quote_group or '기본 견적서'
        return f"{self.schedule_id} - {label}"

    class Meta:
        verbose_name = "견적서 구분별 기타사항"
        verbose_name_plural = "견적서 구분별 기타사항"
        unique_together = ('schedule', 'quote_group')
        indexes = [
            models.Index(fields=['schedule', 'quote_group'], name='schedule_quote_note_idx'),
        ]

# 히스토리 (History) 모델
class History(models.Model):
    ACTION_CHOICES = [
        ('customer_meeting', '고객 미팅'),
        ('quote', '견적'),
        ('delivery_schedule', '납품 일정'),
        ('service', '메모'),
        ('memo', '메모'),
    ]
    
    SERVICE_STATUS_CHOICES = [
        ('received', '접수'),
        ('in_progress', '진행중'),
        ('cancelled', '취소'),
        ('completed', '완료'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="활동 사용자")
    company = models.ForeignKey(UserCompany, on_delete=models.CASCADE, null=True, blank=True, verbose_name="소속 회사")
    followup = models.ForeignKey(FollowUp, on_delete=models.CASCADE, related_name='histories', verbose_name="관련 고객 정보", blank=True, null=True)
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, related_name='histories', verbose_name="관련 부서/연구실", blank=True, null=True)
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE, blank=True, null=True, related_name='histories', verbose_name="관련 일정")
    personal_schedule = models.ForeignKey('PersonalSchedule', on_delete=models.CASCADE, blank=True, null=True, related_name='histories', verbose_name="관련 개인 일정", help_text="개인 일정에 대한 댓글")
    parent_history = models.ForeignKey('self', on_delete=models.CASCADE, blank=True, null=True, 
                                     related_name='reply_memos', verbose_name="부모 히스토리",
                                     help_text="댓글 메모의 경우 원본 히스토리를 참조합니다")
    action_type = models.CharField(max_length=50, choices=ACTION_CHOICES, verbose_name="활동 유형")
    service_status = models.CharField(max_length=20, choices=SERVICE_STATUS_CHOICES, default='received', blank=True, null=True, verbose_name="서비스 상태", help_text="서비스 활동인 경우에만 해당")
    content = models.TextField(blank=True, null=True, verbose_name="내용")
    delivery_amount = models.DecimalField(max_digits=15, decimal_places=0, blank=True, null=True, verbose_name="납품 금액 (원)", help_text="납품 일정인 경우 금액을 입력하세요 (0원 입력 가능)")
    delivery_items = models.TextField(blank=True, null=True, verbose_name="납품 품목", help_text="납품 일정인 경우 품목을 입력하세요")
    delivery_date = models.DateField(blank=True, null=True, verbose_name="납품 날짜", help_text="납품 일정인 경우 실제 납품 날짜를 입력하세요")
    meeting_date = models.DateField(blank=True, null=True, verbose_name="미팅 날짜", help_text="고객 미팅인 경우 실제 미팅 날짜를 입력하세요")
    
    # 구조화된 미팅 노트 필드 (고객 미팅 전용)
    meeting_situation = models.TextField(blank=True, null=True, verbose_name="오늘 상황", help_text="미팅에서 파악한 오늘의 상황을 기록하세요")
    meeting_researcher_quote = models.TextField(blank=True, null=True, verbose_name="연구원이 한 말(직접 인용)", help_text="연구원이 직접 한 말을 인용하여 기록하세요")
    meeting_confirmed_facts = models.TextField(blank=True, null=True, verbose_name="내가 확인한 사실", help_text="미팅에서 직접 확인한 사실을 기록하세요")
    meeting_obstacles = models.TextField(blank=True, null=True, verbose_name="장애물/반대", help_text="영업 진행에 장애물이나 반대 의견을 기록하세요")
    meeting_next_action = models.TextField(blank=True, null=True, verbose_name="다음 액션", help_text="미팅 이후 수행할 다음 액션을 기록하세요")
    
    tax_invoice_issued = models.BooleanField(default=False, verbose_name="세금계산서 발행 여부")
    old_value = models.TextField(blank=True, null=True, verbose_name="이전 값")
    new_value = models.TextField(blank=True, null=True, verbose_name="새로운 값")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True, 
                                   related_name='created_histories', verbose_name="실제 작성자",
                                   help_text="매니저가 작성한 메모인 경우 매니저 정보가 저장됩니다")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="활동 시간")

    # 다음 할 일 (영업보고 후속 액션)
    next_action = models.TextField(blank=True, null=True, verbose_name="다음 할 일",
                                   help_text="이번 활동 이후 수행할 다음 액션을 기록하세요")
    next_action_date = models.DateField(blank=True, null=True, verbose_name="다음 예정일",
                                        help_text="다음 액션 예정일을 선택하세요")
    # 관리자 검토
    reviewed_at = models.DateTimeField(blank=True, null=True, verbose_name="관리자 검토 완료 시각")
    reviewer = models.ForeignKey(User, on_delete=models.SET_NULL, blank=True, null=True,
                                 related_name='reviewed_histories', verbose_name="검토 관리자")

    def __str__(self):
        followup_name = self.followup.customer_name if self.followup else "일반 메모"
        return f"{followup_name} - {self.get_action_type_display()} ({self.created_at.strftime('%Y-%m-%d %H:%M')})"

    def get_files_summary(self):
        """첨부파일 요약 정보 반환"""
        file_count = self.files.count()
        if file_count == 0:
            return "파일: 없음"
        elif file_count == 1:
            first_file = self.files.first()
            return f'파일: "{first_file.original_filename}"'
        else:
            first_file = self.files.first()
            return f'파일: "{first_file.original_filename}" 외 {file_count - 1}개'
    
    def is_manager_memo(self):
        """매니저 메모인지 확인"""
        if not self.parent_history or self.action_type != 'memo':
            return False
        # created_by가 있고 실제 담당자와 다르면 매니저 메모
        return self.created_by and self.created_by != self.user
    
    def is_reply_memo(self):
        """답글 메모인지 확인 (매니저 메모 + 실무자 메모)"""
        return self.parent_history and self.action_type == 'memo'
    
    def get_memo_author(self):
        """메모 작성자 반환"""
        if self.is_manager_memo():
            return self.created_by
        return self.user

    class Meta:
        verbose_name = "활동 히스토리"
        verbose_name_plural = "활동 히스토리 목록"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', '-created_at'], name='hist_user_created_idx'),
            models.Index(fields=['user', 'action_type', '-created_at'], name='hist_user_action_date_idx'),
            models.Index(fields=['user', 'parent_history', '-created_at'], name='hist_user_parent_date_idx'),
            models.Index(fields=['user', 'parent_history', 'next_action_date'], name='hist_user_parent_next_idx'),
            models.Index(fields=['followup', 'parent_history', '-created_at'], name='hist_follow_parent_created_idx'),
            models.Index(fields=['department', 'parent_history', '-created_at'], name='hist_dept_parent_created_idx'),
            models.Index(fields=['user', 'next_action_date'], name='hist_user_next_idx'),
            models.Index(fields=['schedule', '-created_at'], name='hist_sched_created_idx'),
        ]


class AIWorkspaceActionFeedback(models.Model):
    """AI 추천 실행 목록에 대한 사용자의 현장 답변과 AI 판단 기록."""

    STATUS_CHOICES = [
        ('answered', '답변 기록'),
        ('next_action', '다음 액션'),
        ('resolved', '종료'),
        ('dismissed', '목록 제외'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_workspace_action_feedbacks', verbose_name="사용자")
    followup = models.ForeignKey(
        FollowUp,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ai_workspace_action_feedbacks',
        verbose_name="관련 고객",
    )
    history = models.ForeignKey(
        History,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ai_workspace_action_feedbacks',
        verbose_name="생성된 영업노트",
    )
    action_id = models.CharField(max_length=160, verbose_name="AI 액션 ID")
    action_kind = models.CharField(max_length=50, blank=True, default='', verbose_name="AI 액션 유형")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='answered', verbose_name="처리 상태")
    feedback = models.TextField(verbose_name="현장 답변")
    ai_result = models.JSONField(default=dict, blank=True, verbose_name="AI 판단 결과")
    action_snapshot = models.JSONField(default=dict, blank=True, verbose_name="액션 스냅샷")
    resolved_at = models.DateTimeField(blank=True, null=True, verbose_name="종료 시각")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        return f"{self.user.username} - {self.action_id} ({self.get_status_display()})"

    class Meta:
        verbose_name = "AI 추천 실행 답변"
        verbose_name_plural = "AI 추천 실행 답변 목록"
        ordering = ['-updated_at']
        unique_together = ('user', 'action_id')
        indexes = [
            models.Index(fields=['user', 'action_id'], name='ai_fb_user_action_idx'),
            models.Index(fields=['user', 'status', '-updated_at'], name='ai_fb_user_status_idx'),
            models.Index(fields=['followup', 'status'], name='ai_fb_follow_status_idx'),
        ]


class AIWorkspaceQuestionFeedback(models.Model):
    """AI Workspace 질문 답변에 대한 사용자의 품질 피드백."""

    RATING_CHOICES = [
        ('helpful', '좋음'),
        ('needs_style', '방향 수정'),
        ('incorrect', '틀림'),
    ]

    SCOPE_CHOICES = [
        ('all', '전체 부서'),
        ('department', '부서'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_workspace_question_feedbacks', verbose_name="사용자")
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ai_workspace_question_feedbacks',
        verbose_name="관련 부서",
    )
    scope_type = models.CharField(max_length=20, choices=SCOPE_CHOICES, default='department', verbose_name="질문 범위")
    question = models.TextField(verbose_name="질문")
    answer_snapshot = models.JSONField(default=dict, blank=True, verbose_name="답변 스냅샷")
    source = models.CharField(max_length=30, blank=True, default='', verbose_name="답변 출처")
    rating = models.CharField(max_length=20, choices=RATING_CHOICES, verbose_name="평가")
    comment = models.TextField(blank=True, default='', verbose_name="수정 코멘트")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        return f"{self.user.username} - {self.get_rating_display()} ({self.scope_type})"

    class Meta:
        verbose_name = "AI 질문 답변 피드백"
        verbose_name_plural = "AI 질문 답변 피드백 목록"
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['user', 'rating', '-updated_at'], name='ai_qfb_user_rating_idx'),
            models.Index(fields=['user', 'department', '-updated_at'], name='ai_qfb_user_dept_idx'),
            models.Index(fields=['department', 'rating'], name='ai_qfb_dept_rating_idx'),
        ]


class AIWorkspaceQuestionLog(models.Model):
    """AI Workspace 부서 질문과 답변 스냅샷 기록."""

    SCOPE_CHOICES = [
        ('all', '전체 부서'),
        ('department', '부서'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_workspace_question_logs', verbose_name="사용자")
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ai_workspace_question_logs',
        verbose_name="관련 부서",
    )
    scope_type = models.CharField(max_length=20, choices=SCOPE_CHOICES, default='department', verbose_name="질문 범위")
    question = models.TextField(verbose_name="질문")
    answer_snapshot = models.JSONField(default=dict, blank=True, verbose_name="답변 스냅샷")
    source = models.CharField(max_length=30, blank=True, default='', verbose_name="답변 출처")
    model = models.CharField(max_length=60, blank=True, default='', verbose_name="선택 모델")
    web_search_used = models.BooleanField(default=False, verbose_name="웹 검색 사용")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        return f"{self.user.username} - {self.scope_type} question ({self.created_at:%Y-%m-%d})"

    class Meta:
        verbose_name = "AI 질문 답변 기록"
        verbose_name_plural = "AI 질문 답변 기록 목록"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['user', 'department', '-created_at'], name='ai_qlog_user_dept_idx'),
            models.Index(fields=['user', '-created_at'], name='ai_qlog_user_created_idx'),
        ]


class AIWorkspaceMemory(models.Model):
    """사용자가 검수해서 다음 AI 답변에 반영하도록 승인한 기억."""

    SCOPE_CHOICES = [
        ('all', '전체 부서'),
        ('department', '부서'),
    ]

    MEMORY_TYPE_CHOICES = [
        ('fact', '검수 사실'),
        ('correction', '정정'),
        ('preference', '답변 선호'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_workspace_memories', verbose_name="사용자")
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ai_workspace_memories',
        verbose_name="관련 부서",
    )
    source_question_log = models.ForeignKey(
        AIWorkspaceQuestionLog,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_memories',
        verbose_name="출처 질문 기록",
    )
    source_feedback = models.ForeignKey(
        AIWorkspaceQuestionFeedback,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='approved_memories',
        verbose_name="출처 피드백",
    )
    scope_type = models.CharField(max_length=20, choices=SCOPE_CHOICES, default='department', verbose_name="기억 범위")
    memory_type = models.CharField(max_length=20, choices=MEMORY_TYPE_CHOICES, default='fact', verbose_name="기억 유형")
    title = models.CharField(max_length=180, blank=True, default='', verbose_name="제목")
    content = models.TextField(verbose_name="검수 기억")
    is_active = models.BooleanField(default=True, verbose_name="활성")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        title = self.title or self.content[:40]
        return f"{self.user.username} - {self.get_memory_type_display()} - {title}"

    class Meta:
        verbose_name = "AI 검수 기억"
        verbose_name_plural = "AI 검수 기억 목록"
        ordering = ['-updated_at']
        indexes = [
            models.Index(fields=['user', 'department', 'is_active', '-updated_at'], name='ai_mem_user_dept_active_idx'),
            models.Index(fields=['user', 'scope_type', 'is_active', '-updated_at'], name='ai_mem_user_scope_active_idx'),
            models.Index(fields=['source_question_log'], name='ai_mem_source_qlog_idx'),
        ]


class AIWorkspaceAnswerDirection(models.Model):
    """AI Workspace 부서별 현재 답변 방향성."""

    SCOPE_CHOICES = [
        ('department', '부서'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='ai_workspace_answer_directions', verbose_name="사용자")
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='ai_workspace_answer_directions',
        verbose_name="관련 부서",
    )
    scope_type = models.CharField(max_length=20, choices=SCOPE_CHOICES, default='department', verbose_name="답변 범위")
    direction = models.TextField(blank=True, default='', verbose_name="현재 답변 방향")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        return f"{self.user.username} - {self.department} answer direction"

    class Meta:
        verbose_name = "AI 현재 답변 방향"
        verbose_name_plural = "AI 현재 답변 방향 목록"
        ordering = ['-updated_at']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'department', 'scope_type'],
                name='ai_answer_direction_unique',
            ),
        ]
        indexes = [
            models.Index(fields=['user', 'department'], name='ai_dir_user_dept_idx'),
        ]

# 히스토리 첨부파일 (HistoryFile) 모델
class HistoryFile(models.Model):
    history = models.ForeignKey(History, on_delete=models.CASCADE, related_name='files', verbose_name="관련 히스토리")
    file = models.FileField(upload_to='history_files/%Y/%m/', verbose_name="첨부파일")
    original_filename = models.CharField(max_length=255, verbose_name="원본 파일명")
    file_size = models.PositiveIntegerField(verbose_name="파일 크기 (bytes)")
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="업로드한 사용자")
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name="업로드 시간")

    def __str__(self):
        return f"{self.original_filename} ({self.history})"

    def get_file_size_display(self):
        """파일 크기를 읽기 쉬운 형태로 표시"""
        size = self.file_size
        if size < 1024:
            return f"{size} bytes"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        else:
            return f"{size / (1024 * 1024):.1f} MB"

    class Meta:
        verbose_name = "히스토리 첨부파일"
        verbose_name_plural = "히스토리 첨부파일 목록"
        ordering = ['-uploaded_at']


class ScheduleFile(models.Model):
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE, related_name='files', verbose_name="관련 일정")
    file = models.FileField(upload_to='schedule_files/%Y/%m/', verbose_name="첨부파일")
    original_filename = models.CharField(max_length=255, verbose_name="원본 파일명")
    file_size = models.PositiveIntegerField(verbose_name="파일 크기 (bytes)")
    uploaded_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="업로드한 사용자")
    uploaded_at = models.DateTimeField(auto_now_add=True, verbose_name="업로드 시간")

    def __str__(self):
        return f"{self.original_filename} ({self.schedule})"

    def get_file_size_display(self):
        """파일 크기를 읽기 쉬운 형태로 표시"""
        size = self.file_size
        if size < 1024:
            return f"{size} bytes"
        elif size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        else:
            return f"{size / (1024 * 1024):.1f} MB"

    class Meta:
        verbose_name = "일정 첨부파일"
        verbose_name_plural = "일정 첨부파일 목록"
        ordering = ['-uploaded_at']


class CustomerAsset(models.Model):
    """고객 부서/연구실 보유 장비."""

    STATUS_CHOICES = [
        ('active', '사용중'),
        ('inactive', '미사용'),
        ('disposed', '폐기'),
        ('unknown', '미확인'),
    ]

    company = models.ForeignKey(Company, on_delete=models.CASCADE, related_name='customer_assets', verbose_name="업체/학교")
    department = models.ForeignKey(Department, on_delete=models.CASCADE, related_name='customer_assets', verbose_name="부서/연구실")
    primary_followup = models.ForeignKey(
        FollowUp,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='customer_assets',
        verbose_name="주 담당 고객",
    )
    product = models.ForeignKey(
        'Product',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='customer_assets',
        verbose_name="연결 제품",
    )
    asset_name = models.CharField(max_length=200, verbose_name="장비명")
    model_name = models.CharField(max_length=200, blank=True, verbose_name="모델명")
    serial_number = models.CharField(max_length=120, blank=True, verbose_name="시리얼번호")
    purchase_date = models.DateField(null=True, blank=True, verbose_name="구매일")
    install_location = models.CharField(max_length=200, blank=True, verbose_name="설치장소")
    warranty_until = models.DateField(null=True, blank=True, verbose_name="보증 종료일")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name="상태")
    notes = models.TextField(blank=True, verbose_name="메모")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_customer_assets', verbose_name="등록자")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        return f"{self.asset_name} ({self.department})"

    class Meta:
        verbose_name = "고객 보유 장비"
        verbose_name_plural = "고객 보유 장비 목록"
        ordering = ['-updated_at', '-created_at']
        indexes = [
            models.Index(fields=['company', 'department'], name='asset_company_dept_idx'),
            models.Index(fields=['primary_followup', '-updated_at'], name='asset_followup_updated_idx'),
            models.Index(fields=['created_by', '-updated_at'], name='asset_creator_updated_idx'),
            models.Index(fields=['created_by', 'status', '-updated_at', '-created_at'], name='asset_cr_status_upd_idx'),
            models.Index(fields=['serial_number'], name='asset_serial_idx'),
        ]


class ServiceCase(models.Model):
    """서비스 기록 — A/S·수리·점검·교정 한 건. 서비스 메뉴·고객 상세·아침회의·수리완료보고서가 함께 쓴다.

    장비는 `CustomerAsset` 을 등록하지 않아도 장비명·모델·시리얼을 직접 적을 수 있다(asset 은 선택).
    고객(followup)이 없어도 기관만 적어 둘 수 있다 — 아침회의에서 빠르게 적고 나중에 채우는 경우.
    """

    CASE_TYPE_CHOICES = [
        ('service', 'A/S'),
        ('repair', '수리'),
        ('inspection', '점검'),
        ('calibration', '교정'),
        ('install', '설치'),
        ('claim', '클레임'),
        ('exchange', '교환'),
        ('return', '반품'),
        ('other', '기타'),
    ]
    CHARGE_FREE = 'free'
    CHARGE_PAID = 'paid'
    CHARGE_CHOICES = [
        (CHARGE_FREE, '무상'),
        (CHARGE_PAID, '유상'),
    ]
    STATUS_CHOICES = [
        ('received', '접수'),
        ('in_progress', '진행중'),
        ('waiting', '대기'),
        ('completed', '완료'),
        ('cancelled', '취소'),
    ]
    PRIORITY_CHOICES = [
        ('low', '낮음'),
        ('normal', '보통'),
        ('high', '높음'),
        ('urgent', '긴급'),
    ]

    asset = models.ForeignKey(
        CustomerAsset, on_delete=models.SET_NULL, null=True, blank=True, related_name='service_cases', verbose_name="장비",
    )
    followup = models.ForeignKey(FollowUp, on_delete=models.SET_NULL, null=True, blank=True, related_name='service_cases', verbose_name="관련 고객")
    institution = models.CharField(max_length=100, blank=True, verbose_name="기관")
    # 업체(대리점 등)가 맡기고 실제 사용자는 따로 있는 경우. followup/institution 은 사용자(엔드유저) 쪽이다.
    requester_followup = models.ForeignKey(
        FollowUp, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='requested_service_cases', verbose_name="의뢰처 고객",
    )
    requester_name = models.CharField(max_length=200, blank=True, verbose_name="의뢰 업체")
    requester_contact = models.CharField(max_length=200, blank=True, verbose_name="의뢰처 담당자/연락처")
    title = models.CharField(max_length=200, blank=True, verbose_name="한 줄 요약")
    equipment_name = models.CharField(max_length=200, blank=True, verbose_name="장비명")
    brand = models.CharField(max_length=200, blank=True, verbose_name="브랜드")
    serial_number = models.CharField(max_length=120, blank=True, verbose_name="시리얼번호")
    case_type = models.CharField(max_length=30, choices=CASE_TYPE_CHOICES, default='service', verbose_name="케이스 유형")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='received', verbose_name="상태")
    priority = models.CharField(max_length=20, choices=PRIORITY_CHOICES, default='normal', verbose_name="우선순위")
    received_date = models.DateField(verbose_name="서비스일")
    due_date = models.DateField(null=True, blank=True, verbose_name="처리 예정일")
    completed_date = models.DateField(null=True, blank=True, verbose_name="완료일")
    symptom = models.TextField(blank=True, verbose_name="증상/요청")
    diagnosis = models.TextField(blank=True, verbose_name="점검 결과")
    resolution = models.TextField(blank=True, verbose_name="처리 내용")
    charge_type = models.CharField(max_length=10, choices=CHARGE_CHOICES, default=CHARGE_FREE, verbose_name="유상/무상")
    charge_amount = models.DecimalField(max_digits=15, decimal_places=0, null=True, blank=True, verbose_name="청구 금액 (원)")
    meeting_position = models.PositiveIntegerField(default=0, verbose_name="아침회의 표시 순서")
    service_report = models.FileField(upload_to='service_reports/%Y/%m/', null=True, blank=True, verbose_name="서비스 리포트")
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='assigned_service_cases', verbose_name="담당자")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_service_cases', verbose_name="등록자")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        subject = self.title or self.equipment_name or (self.asset.asset_name if self.asset_id else '') or self.institution
        return f"{subject} - {self.get_case_type_display()} ({self.get_status_display()})"

    class Meta:
        verbose_name = "서비스 케이스"
        verbose_name_plural = "서비스 케이스 목록"
        ordering = ['-received_date', '-created_at']
        indexes = [
            models.Index(fields=['asset', 'status'], name='svc_asset_status_idx'),
            models.Index(fields=['asset', '-received_date', '-created_at'], name='svc_asset_received_created_idx'),
            models.Index(fields=['followup', '-received_date'], name='svc_followup_date_idx'),
            models.Index(fields=['created_by', '-received_date'], name='svc_creator_date_idx'),
            models.Index(fields=['status', 'due_date'], name='svc_status_due_idx'),
            models.Index(fields=['assigned_to', '-received_date'], name='svc_assigned_date_idx'),
            models.Index(fields=['serial_number'], name='svc_serial_idx'),
        ]


class ServiceEquipment(models.Model):
    """서비스 한 건에서 본 장비. 한 번 방문에 여러 대를 보는 경우가 있어 따로 둔다.

    첫 번째 장비는 `ServiceCase.equipment_name/brand/serial_number` 에도 그대로 옮겨 둔다
    (고객 상세·관리자 화면처럼 장비 하나만 보여주는 곳이 그 칸을 쓴다).
    """

    case = models.ForeignKey(ServiceCase, on_delete=models.CASCADE, related_name='equipments', verbose_name="서비스")
    name = models.CharField(max_length=200, blank=True, verbose_name="장비명")
    brand = models.CharField(max_length=200, blank=True, verbose_name="브랜드")
    serial_number = models.CharField(max_length=120, blank=True, verbose_name="시리얼번호")
    note = models.CharField(max_length=300, blank=True, verbose_name="장비별 메모")
    position = models.PositiveIntegerField(default=0, verbose_name="순서")

    def __str__(self):
        return ' '.join(part for part in (self.brand, self.name, self.serial_number) if part) or '장비'

    class Meta:
        verbose_name = "서비스 장비"
        verbose_name_plural = "서비스 장비 목록"
        ordering = ['position', 'id']
        indexes = [
            models.Index(fields=['serial_number'], name='svc_equip_serial_idx'),
        ]


class ServicePart(models.Model):
    """서비스 한 건에서 교체·사용한 부품."""

    case = models.ForeignKey(ServiceCase, on_delete=models.CASCADE, related_name='parts', verbose_name="서비스")
    # 제품 목록에서 고른 부품. 제품이 지워져도 부품명·품번·단가는 남는다.
    product = models.ForeignKey(
        'Product', on_delete=models.SET_NULL, null=True, blank=True, related_name='service_parts', verbose_name="제품",
    )
    name = models.CharField(max_length=200, verbose_name="부품명")
    part_number = models.CharField(max_length=100, blank=True, verbose_name="품번")
    quantity = models.PositiveIntegerField(default=1, verbose_name="수량")
    unit_price = models.DecimalField(max_digits=15, decimal_places=0, null=True, blank=True, verbose_name="단가 (원)")
    position = models.PositiveIntegerField(default=0, verbose_name="순서")

    def __str__(self):
        return f"{self.name} x{self.quantity}"

    class Meta:
        verbose_name = "서비스 교체 부품"
        verbose_name_plural = "서비스 교체 부품 목록"
        ordering = ['position', 'id']


class CustomerStock(models.Model):
    """고객 재고 — 한 랩이 사 둔 품목(보통 견적 한 장)을 우리가 보관하며 필요할 때 빼 주는 장부.

    품목 줄(`CustomerStockItem`)에 처음 수량을 두고, 뺄 때마다 `CustomerStockRelease` 를 쌓는다.
    남은 수량 = 처음 수량 - 뺀 수량 합.
    """

    followup = models.ForeignKey(
        'FollowUp', on_delete=models.PROTECT, related_name='customer_stocks', verbose_name="고객(랩)",
    )
    title = models.CharField(max_length=200, blank=True, verbose_name="이름", help_text="예: 11월 연구재료")
    reference = models.CharField(max_length=100, blank=True, verbose_name="견적 번호")
    note = models.TextField(blank=True, verbose_name="메모")
    owner = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name='customer_stocks', verbose_name="담당자",
    )
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_customer_stocks', verbose_name="만든 사람",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        return f"{self.followup} {self.title}".strip()

    class Meta:
        verbose_name = "고객 재고"
        verbose_name_plural = "고객 재고 목록"
        ordering = ['-created_at', '-id']


class CustomerStockItem(models.Model):
    """고객 재고의 품목 한 줄(처음 받은 수량)."""

    stock = models.ForeignKey(CustomerStock, on_delete=models.CASCADE, related_name='items', verbose_name="고객 재고")
    product = models.ForeignKey(
        'Product', on_delete=models.SET_NULL, null=True, blank=True, related_name='customer_stock_items', verbose_name="제품",
    )
    code = models.CharField(max_length=100, blank=True, verbose_name="품목코드")
    name = models.CharField(max_length=300, verbose_name="품목명")
    unit = models.CharField(max_length=20, blank=True, verbose_name="단위")
    quantity = models.PositiveIntegerField(verbose_name="처음 수량")
    unit_price = models.DecimalField(
        max_digits=15, decimal_places=0, null=True, blank=True, verbose_name="단가 (부가세 별도)",
    )
    position = models.PositiveIntegerField(default=0, verbose_name="순서")

    def __str__(self):
        return f"{self.code or self.name} x{self.quantity}"

    class Meta:
        verbose_name = "고객 재고 품목"
        verbose_name_plural = "고객 재고 품목 목록"
        ordering = ['position', 'id']


class CustomerStockRelease(models.Model):
    """고객 재고에서 뺀 기록(언제 · 무엇을 · 몇 개)."""

    item = models.ForeignKey(CustomerStockItem, on_delete=models.CASCADE, related_name='releases', verbose_name="품목")
    quantity = models.PositiveIntegerField(verbose_name="뺀 수량")
    released_on = models.DateField(verbose_name="뺀 날")
    note = models.CharField(max_length=200, blank=True, verbose_name="메모")
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name='customer_stock_releases', verbose_name="입력한 사람",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="입력 시각")

    def __str__(self):
        return f"{self.released_on} {self.item_id} -{self.quantity}"

    class Meta:
        verbose_name = "고객 재고 출고"
        verbose_name_plural = "고객 재고 출고 목록"
        ordering = ['-released_on', '-id']


class CalibrationRecord(models.Model):
    """고객 장비 교정 이력."""

    RESULT_CHOICES = [
        ('pass', '적합'),
        ('fail', '부적합'),
        ('adjusted', '조정 완료'),
        ('pending', '확인중'),
    ]

    asset = models.ForeignKey(CustomerAsset, on_delete=models.CASCADE, related_name='calibration_records', verbose_name="장비")
    followup = models.ForeignKey(FollowUp, on_delete=models.SET_NULL, null=True, blank=True, related_name='calibration_records', verbose_name="관련 고객")
    calibration_date = models.DateField(verbose_name="교정일")
    next_due_date = models.DateField(null=True, blank=True, verbose_name="다음 교정 예정일")
    result = models.CharField(max_length=20, choices=RESULT_CHOICES, default='pass', verbose_name="결과")
    certificate_file = models.FileField(upload_to='calibration_certificates/%Y/%m/', null=True, blank=True, verbose_name="교정 성적서")
    notes = models.TextField(blank=True, verbose_name="메모")
    performed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='performed_calibrations', verbose_name="교정 담당자")
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='created_calibration_records', verbose_name="등록자")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        return f"{self.asset.asset_name} - {self.calibration_date}"

    class Meta:
        verbose_name = "교정 이력"
        verbose_name_plural = "교정 이력 목록"
        ordering = ['-calibration_date', '-created_at']
        indexes = [
            models.Index(fields=['asset', '-calibration_date'], name='cal_asset_date_idx'),
            models.Index(fields=['followup', '-calibration_date'], name='cal_followup_date_idx'),
            models.Index(fields=['next_due_date'], name='cal_next_due_idx'),
            models.Index(fields=['created_by', '-calibration_date'], name='cal_creator_date_idx'),
        ]

# 납품 품목 (DeliveryItem) 모델
class DeliveryItem(models.Model):
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE, related_name='delivery_items_set', verbose_name="일정", blank=True, null=True)
    history = models.ForeignKey(History, on_delete=models.CASCADE, related_name='delivery_items_set', verbose_name="히스토리", blank=True, null=True)
    
    # 제품 마스터 연동 (기존 데이터 호환성을 위해 null 허용)
    product = models.ForeignKey('Product', on_delete=models.SET_NULL, null=True, blank=True, 
                               related_name='delivery_items', verbose_name="제품")
    source_quote_schedule = models.ForeignKey(
        Schedule,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='imported_delivery_items',
        verbose_name="원본 견적 일정",
        help_text="견적 품목을 납품으로 불러온 경우 원본 견적 일정입니다.",
    )
    source_quote_item = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='delivery_imports',
        verbose_name="원본 견적 품목",
        help_text="견적 품목을 납품으로 불러온 경우 원본 견적 품목 라인입니다.",
    )
    
    # 기존 필드들 (product가 없을 때 직접 입력)
    item_name = models.CharField(max_length=200, verbose_name="품목명")
    quantity = models.PositiveIntegerField(verbose_name="수량")
    unit = models.CharField(max_length=50, default="EA", verbose_name="단위")
    unit_price = models.DecimalField(max_digits=15, decimal_places=0, blank=True, null=True, verbose_name="단가")
    discount_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name="할인율(%)")
    discount_unit_price = models.DecimalField(max_digits=15, decimal_places=0, blank=True, null=True, verbose_name="할인단가")
    total_price = models.DecimalField(max_digits=15, decimal_places=0, blank=True, null=True, verbose_name="총액")
    tax_invoice_issued = models.BooleanField(default=False, verbose_name="세금계산서 발행여부")
    card_payment_received = models.BooleanField(default=False, verbose_name="카드결제 확인")
    receivable_settled = models.BooleanField(default=False, verbose_name="외상 수금 완료")
    receivable_settled_at = models.DateTimeField(null=True, blank=True, verbose_name="외상 수금 완료일시")
    receivable_settled_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='receivable_settled_items',
        verbose_name="외상 수금 처리자",
    )
    quote_group = models.CharField(max_length=100, blank=True, default='', verbose_name="견적서 구분")
    notes = models.TextField(blank=True, null=True, verbose_name="비고")
    option_description = models.TextField(blank=True, null=True, verbose_name="옵션/별도 설명")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def get_effective_unit_price(self):
        """견적/납품 계산에 적용할 최종 단가를 반환한다."""
        from decimal import Decimal, ROUND_HALF_UP

        if self.unit_price is None:
            return None

        unit_price = Decimal(str(self.unit_price))
        if self.discount_unit_price is not None:
            discount_price = Decimal(str(self.discount_unit_price))
            discount_rate = Decimal(str(self.discount_rate or 0))
            if discount_price <= 0 and discount_rate <= 0 and unit_price > 0:
                return unit_price
            return max(discount_price, Decimal('0'))

        discount_rate = Decimal(str(self.discount_rate or 0))
        if discount_rate <= 0:
            return unit_price

        discount_rate = min(discount_rate, Decimal('100'))
        return (unit_price * (Decimal('100') - discount_rate) / Decimal('100')).quantize(
            Decimal('1'),
            rounding=ROUND_HALF_UP,
        )

    def save(self, *args, **kwargs):
        # product가 선택된 경우 제품 정보로 자동 채우기
        if self.product:
            self.item_name = self.product.product_code
            
            # 단위 자동 설정
            if hasattr(self.product, 'unit') and self.product.unit:
                self.unit = self.product.unit
            
            # 단가가 명시적으로 None인 경우에만 제품 가격 사용 (0 포함 모든 숫자는 유지)
            if self.unit_price is None:
                self.unit_price = self.product.get_current_price()

        if self.unit_price is not None:
            from decimal import Decimal, ROUND_HALF_UP

            unit_price = Decimal(str(self.unit_price))
            discount_rate = Decimal(str(self.discount_rate or 0))
            if self.discount_unit_price is not None:
                discount_price = Decimal(str(self.discount_unit_price))
                if discount_price <= 0 and discount_rate <= 0 and unit_price > 0:
                    self.discount_unit_price = None
            if self.discount_unit_price is None and discount_rate > 0:
                discount_rate = min(discount_rate, Decimal('100'))
                self.discount_unit_price = (
                    unit_price * (Decimal('100') - discount_rate) / Decimal('100')
                ).quantize(Decimal('1'), rounding=ROUND_HALF_UP)
            elif self.discount_unit_price is not None and discount_rate <= 0 and unit_price > 0:
                discount_price = Decimal(str(self.discount_unit_price))
                if discount_price < unit_price:
                    self.discount_rate = (
                        (Decimal('1') - (discount_price / unit_price)) * Decimal('100')
                    ).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
        
        # 총액(= 매출 기준 금액) 자동 계산 — 연결된 일정의 부가세 모드를 따른다(reporting/vat.py).
        # unit_price가 None이 아니고 quantity가 있을 때만 계산 (0도 유효)
        effective_unit_price = self.get_effective_unit_price()
        if effective_unit_price is not None and self.quantity:
            from reporting.vat import item_gross_total
            self.total_price = item_gross_total(self, unit_price=effective_unit_price)
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.item_name} ({self.quantity}{self.unit})"

    class Meta:
        verbose_name = "납품 품목"
        verbose_name_plural = "납품 품목 목록"
        ordering = ['created_at']
        indexes = [
            models.Index(fields=['tax_invoice_issued', 'receivable_settled'], name='delivery_receivable_idx'),
            models.Index(fields=['card_payment_received'], name='delivery_card_paid_idx'),
            models.Index(fields=['schedule', 'tax_invoice_issued'], name='delivery_sched_tax_idx'),
        ]


# ============================================
# 펀넬 관리 시스템 모델들
# ============================================

# 제품 (Product) 모델
class Product(models.Model):
    # 기본 정보
    product_code = models.CharField(max_length=50, unique=True, verbose_name="제품 코드 (품번)")
    
    # 규격 및 단위
    unit = models.CharField(max_length=50, default="EA", verbose_name="단위")
    specification = models.CharField(max_length=200, blank=True, verbose_name="규격")
    
    # 가격
    standard_price = models.DecimalField(max_digits=15, decimal_places=0, verbose_name="정상가 (단가)")
    
    # 프로모션
    is_promo = models.BooleanField(default=False, verbose_name="프로모션 여부")
    promo_price = models.DecimalField(max_digits=15, decimal_places=0, null=True, blank=True, verbose_name="프로모션 가격")
    promo_start = models.DateField(null=True, blank=True, verbose_name="프로모션 시작일")
    promo_end = models.DateField(null=True, blank=True, verbose_name="프로모션 종료일")
    
    # 상태
    is_active = models.BooleanField(default=True, verbose_name="판매 가능")
    
    # 설명
    description = models.TextField(blank=True, null=True, verbose_name="제품 설명")
    specifications = models.JSONField(default=dict, blank=True, verbose_name="제품 사양")
    
    # 통계
    total_quoted = models.IntegerField(default=0, verbose_name="총 견적 횟수")
    total_sold = models.IntegerField(default=0, verbose_name="총 판매 횟수")
    
    # 생성자 정보 (회사별 제품 구분용)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="생성자")
    
    # 타임스탬프
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")
    
    def __str__(self):
        return self.product_code
    
    def get_current_price(self):
        """현재 적용 가격 반환."""
        return self.standard_price
    
    class Meta:
        verbose_name = "제품"
        verbose_name_plural = "제품 목록"
        ordering = ['product_code']


class DemoRecord(models.Model):
    STATUS_SCHEDULED = 'scheduled'
    STATUS_ACTIVE = 'active'
    STATUS_RETURNED = 'returned'
    STATUS_CONVERTED = 'converted'
    STATUS_CANCELLED = 'cancelled'
    STATUS_CHOICES = [
        (STATUS_SCHEDULED, '예정'),
        (STATUS_ACTIVE, '진행중'),
        (STATUS_RETURNED, '회수완료'),
        (STATUS_CONVERTED, '구매전환'),
        (STATUS_CANCELLED, '취소'),
    ]

    company = models.ForeignKey(
        Company,
        on_delete=models.CASCADE,
        related_name='demo_records',
        verbose_name='업체/학교',
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        related_name='demo_records',
        verbose_name='부서/연구실',
    )
    followup = models.ForeignKey(
        FollowUp,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='demo_records',
        verbose_name='담당자/고객',
    )
    product = models.ForeignKey(
        Product,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='demo_records',
        verbose_name='제품',
    )
    product_name = models.CharField(max_length=200, blank=True, verbose_name='제품명 백업')
    serial_number = models.CharField(max_length=100, blank=True, verbose_name='시리얼/식별번호')
    quantity = models.PositiveIntegerField(default=1, verbose_name='수량')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default=STATUS_ACTIVE, verbose_name='상태')
    start_date = models.DateField(null=True, blank=True, verbose_name='시작일')
    expected_return_date = models.DateField(null=True, blank=True, verbose_name='반납 예정일')
    returned_date = models.DateField(null=True, blank=True, verbose_name='회수일')
    owner = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='owned_demo_records',
        verbose_name='담당자',
    )
    notes = models.TextField(blank=True, verbose_name='메모')
    created_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_demo_records',
        verbose_name='등록자',
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='생성일')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='수정일')

    def __str__(self):
        product_label = self.product.product_code if self.product_id else self.product_name or '데모 제품'
        return f'{self.department} - {product_label}'

    def save(self, *args, **kwargs):
        if self.product_id and not self.product_name:
            self.product_name = self.product.product_code
        if self.department_id and not self.company_id:
            self.company = self.department.company
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = '데모 기록'
        verbose_name_plural = '데모 기록 목록'
        ordering = ['-updated_at', '-created_at']
        indexes = [
            models.Index(fields=['status', 'start_date'], name='demo_status_start_idx'),
            models.Index(fields=['department', 'status'], name='demo_dept_status_idx'),
            models.Index(fields=['followup', 'status'], name='demo_followup_status_idx'),
            models.Index(fields=['product', 'status'], name='demo_product_status_idx'),
            models.Index(fields=['owner', 'status'], name='demo_owner_status_idx'),
        ]


# 견적 (Quote) 모델
class Quote(models.Model):
    STAGE_CHOICES = [
        ('draft', '초안'),
        ('sent', '발송완료'),
        ('review', '검토중'),
        ('negotiation', '협상중'),
        ('approved', '승인'),
        ('rejected', '거절'),
        ('expired', '만료'),
        ('converted', '계약전환'),
    ]
    
    # 기본 정보
    quote_number = models.CharField(max_length=50, unique=True, verbose_name="견적번호")
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE, related_name='quotes', verbose_name="관련 일정")
    followup = models.ForeignKey(FollowUp, on_delete=models.CASCADE, related_name='quotes', verbose_name="관련 고객")
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="담당자")
    
    # 견적 상세
    quote_date = models.DateField(auto_now_add=True, verbose_name="견적일")
    valid_until = models.DateField(verbose_name="유효기한")
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES, default='draft', verbose_name="견적 상태")
    
    # 금액
    subtotal = models.DecimalField(max_digits=15, decimal_places=0, default=0, verbose_name="소계")
    discount_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name="할인율(%)")
    discount_amount = models.DecimalField(max_digits=15, decimal_places=0, default=0, verbose_name="할인액")
    tax_amount = models.DecimalField(max_digits=15, decimal_places=0, default=0, verbose_name="부가세")
    total_amount = models.DecimalField(max_digits=15, decimal_places=0, default=0, verbose_name="총액")
    
    # 영업 예측
    probability = models.IntegerField(default=50, verbose_name="성공 확률(%)")
    expected_close_date = models.DateField(null=True, blank=True, verbose_name="예상 계약일")
    weighted_revenue = models.DecimalField(max_digits=15, decimal_places=0, default=0, verbose_name="가중 매출")
    
    # 전환 추적
    converted_to_delivery = models.BooleanField(default=False, verbose_name="납품 전환 여부")
    converted_history = models.ForeignKey(History, null=True, blank=True, on_delete=models.SET_NULL,
                                         related_name='source_quote', verbose_name="전환된 납품 기록")
    
    # 메모
    notes = models.TextField(blank=True, null=True, verbose_name="메모")
    customer_feedback = models.TextField(blank=True, null=True, verbose_name="고객 피드백")
    
    # 타임스탬프
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")
    
    def save(self, *args, **kwargs):
        self.probability = normalize_probability_to_five(self.probability)
        if self.probability is None:
            self.probability = 0

        # 할인액 계산
        if self.discount_rate > 0:
            self.discount_amount = self.subtotal * (Decimal(str(self.discount_rate)) / Decimal('100'))
        else:
            self.discount_amount = 0

        taxable_amount = self.subtotal - self.discount_amount

        # 부가세 모드: 연결된 Schedule 의 vat_mode (reporting/vat.py 가 단일 출처)
        from reporting.vat import schedule_vat_mode, split_amount
        _supply, self.tax_amount, self.total_amount = split_amount(
            taxable_amount, schedule_vat_mode(self.schedule) if self.schedule_id else 'excluded'
        )

        # 가중매출 계산
        self.weighted_revenue = self.total_amount * (Decimal(str(self.probability)) / Decimal('100'))

        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.quote_number} - {self.followup.customer_name}"
    
    class Meta:
        verbose_name = "견적"
        verbose_name_plural = "견적 목록"
        ordering = ['-quote_date']


# 견적 항목 (QuoteItem) 모델
class QuoteItem(models.Model):
    quote = models.ForeignKey(Quote, on_delete=models.CASCADE, related_name='items', verbose_name="견적")
    product = models.ForeignKey(Product, on_delete=models.PROTECT, related_name='quoteitems', verbose_name="제품")
    
    # 수량 및 가격
    quantity = models.IntegerField(default=1, verbose_name="수량")
    unit_price = models.DecimalField(max_digits=15, decimal_places=0, verbose_name="단가")
    discount_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name="할인율(%)")
    subtotal = models.DecimalField(max_digits=15, decimal_places=0, default=0, verbose_name="소계")
    
    # 메모
    description = models.TextField(blank=True, null=True, verbose_name="상세 설명")
    
    # 정렬
    order = models.IntegerField(default=0, verbose_name="정렬 순서")
    
    def save(self, *args, **kwargs):
        from decimal import Decimal
        
        # 소계 자동 계산
        base_amount = self.unit_price * self.quantity
        if self.discount_rate > 0:
            discount_amount = base_amount * (Decimal(str(self.discount_rate)) / Decimal('100'))
            self.subtotal = base_amount - discount_amount
        else:
            self.subtotal = base_amount
        
        super().save(*args, **kwargs)
        
        # 견적 총액 재계산
        quote = self.quote
        quote.subtotal = sum(item.subtotal for item in quote.items.all())
        quote.save()
    
    def __str__(self):
        return f"{self.product.name} x {self.quantity}"
    
    class Meta:
        verbose_name = "견적 항목"
        verbose_name_plural = "견적 항목 목록"
        ordering = ['order', 'id']


# 펀넬 단계 (FunnelStage) 모델
class FunnelStage(models.Model):
    STAGE_CHOICES = [
        ('lead', '리드'),
        ('contact', '컨택'),
        ('quote', '견적'),
        ('closing', '클로징'),
        ('won', '수주'),
        ('quote_lost', '견적실패'),
        ('excluded', '펀넬제외'),
    ]
    
    name = models.CharField(max_length=20, choices=STAGE_CHOICES, unique=True, verbose_name="단계 코드")
    display_name = models.CharField(max_length=50, verbose_name="표시명")
    stage_order = models.IntegerField(unique=True, verbose_name="순서")
    
    # 통계 데이터
    default_probability = models.IntegerField(default=50, verbose_name="기본 확률(%)")
    avg_duration_days = models.IntegerField(default=7, verbose_name="평균 체류일")
    
    # UI
    color = models.CharField(max_length=20, default='#667eea', verbose_name="색상")
    icon = models.CharField(max_length=50, default='fa-circle', verbose_name="아이콘")
    
    # 설명
    description = models.TextField(blank=True, verbose_name="설명")
    success_criteria = models.TextField(blank=True, verbose_name="다음 단계 조건")
    
    def __str__(self):
        return self.display_name
    
    class Meta:
        verbose_name = "펀넬 단계"
        verbose_name_plural = "펀넬 단계 목록"
        ordering = ['stage_order']


# 영업 기회 라벨 (OpportunityLabel) 모델
class OpportunityLabel(models.Model):
    """영업 기회를 분류하기 위한 라벨"""
    name = models.CharField(max_length=50, verbose_name="라벨명")
    color = models.CharField(max_length=7, default='#667eea', verbose_name="색상", help_text="HEX 색상 코드 (예: #667eea)")
    description = models.CharField(max_length=200, blank=True, null=True, verbose_name="설명")
    user_company = models.ForeignKey('UserCompany', on_delete=models.CASCADE, related_name='opportunity_labels', verbose_name="소속 회사", null=True, blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="생성자")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")
    is_active = models.BooleanField(default=True, verbose_name="활성화")

    def __str__(self):
        return self.name

    class Meta:
        verbose_name = "영업 기회 라벨"
        verbose_name_plural = "영업 기회 라벨 목록"
        ordering = ['name']
        unique_together = ['name', 'user_company']


# 파이프라인 연간 리셋 기록 — 연도당 1행. 존재하면 그 해는 이미 리셋된 것이다.
class PipelineYearResetLog(models.Model):
    year = models.PositiveIntegerField(unique=True, verbose_name="연도")
    reset_at = models.DateTimeField(auto_now_add=True, verbose_name="리셋 시각")
    affected_count = models.PositiveIntegerField(default=0, verbose_name="리셋된 계정 수")

    def __str__(self):
        return f'{self.year}년 파이프라인 리셋'

    class Meta:
        verbose_name = "파이프라인 연간 리셋 기록"
        verbose_name_plural = "파이프라인 연간 리셋 기록"
        ordering = ['-year']


class PipelineStageChange(models.Model):
    """카드(건)의 파이프라인 단계가 바뀐 이력. 아침회의 "이번 주 움직임"의 원본.

    `from_stage` 가 빈 값이면 새로 만들어진 카드다. 기록 경로는 reporting/pipeline_stage_log.py.
    """

    SOURCE_MANUAL = 'manual'
    SOURCE_AUTO = 'auto'
    SOURCE_BACKFILL = 'backfill'
    SOURCE_CHOICES = [
        (SOURCE_MANUAL, '사용자 변경'),
        (SOURCE_AUTO, '자동 변경'),
        (SOURCE_BACKFILL, '일정 근거 복원'),
    ]

    followup = models.ForeignKey(
        FollowUp, on_delete=models.CASCADE, related_name='stage_changes', verbose_name="카드(건)",
    )
    from_stage = models.CharField(max_length=20, blank=True, default='', verbose_name="이전 단계")
    to_stage = models.CharField(max_length=20, verbose_name="변경 단계")
    source = models.CharField(max_length=10, choices=SOURCE_CHOICES, default=SOURCE_AUTO, verbose_name="변경 경로")
    changed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='pipeline_stage_changes', verbose_name="변경한 사람",
    )
    changed_at = models.DateTimeField(auto_now_add=True, verbose_name="변경 시각")

    def __str__(self):
        return f'{self.followup_id}: {self.from_stage or "신규"} -> {self.to_stage}'

    class Meta:
        verbose_name = "파이프라인 단계 변경 기록"
        verbose_name_plural = "파이프라인 단계 변경 기록"
        ordering = ['-changed_at', '-id']
        indexes = [
            models.Index(fields=['changed_at'], name='stage_change_at_idx'),
            models.Index(fields=['followup', '-changed_at'], name='stage_change_fu_idx'),
        ]


class MeetingActionItem(models.Model):
    """아침회의에서 정한 약속(누가, 언제까지, 무엇을). 끝낼 때까지 다음 회의로 이월된다."""

    STATUS_OPEN = 'open'
    STATUS_DONE = 'done'
    STATUS_CHOICES = [(STATUS_OPEN, '진행 중'), (STATUS_DONE, '완료')]
    KIND_PROMISE = 'promise'
    KIND_REPORT = 'report'
    KIND_CHOICES = [(KIND_PROMISE, '회의 약속'), (KIND_REPORT, '회의 보고')]

    kind = models.CharField(max_length=10, choices=KIND_CHOICES, default=KIND_PROMISE, verbose_name="종류")
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='meeting_action_items', verbose_name="담당자",
    )
    followup = models.ForeignKey(
        FollowUp, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='meeting_action_items', verbose_name="관련 고객",
    )
    title = models.CharField(max_length=200, verbose_name="약속 내용")
    due_date = models.DateField(null=True, blank=True, verbose_name="기한")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default=STATUS_OPEN, verbose_name="상태")
    done_at = models.DateTimeField(null=True, blank=True, verbose_name="완료 시각")
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='created_meeting_action_items', verbose_name="입력한 사람",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")

    def __str__(self):
        return f'{self.owner_id}: {self.title}'

    class Meta:
        verbose_name = "회의 약속"
        verbose_name_plural = "회의 약속"
        ordering = ['status', 'due_date', 'id']
        indexes = [models.Index(fields=['owner', 'status'], name='meeting_action_owner_idx')]


class MeetingDismissedNote(models.Model):
    """아침회의 "다음 액션" 목록에서 숨긴 노트. 노트 자체는 건드리지 않는다."""

    history = models.OneToOneField(
        History, on_delete=models.CASCADE, related_name='meeting_dismissal', verbose_name="영업노트",
    )
    dismissed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='meeting_dismissed_notes', verbose_name="숨긴 사람",
    )
    dismissed_at = models.DateTimeField(auto_now_add=True, verbose_name="숨긴 시각")

    class Meta:
        verbose_name = "회의 다음 액션 숨김"
        verbose_name_plural = "회의 다음 액션 숨김"


class MeetingServiceRecord(models.Model):
    """아침회의 기록용 서비스 메모. 기관만 나누고 나머지는 자유 텍스트다. 고객 카드와 연결하지 않는다."""

    week_start = models.DateField(verbose_name="기준 주(월요일)")
    owner = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name='meeting_service_records', verbose_name="담당자",
    )
    institution = models.CharField(max_length=100, verbose_name="기관")
    content = models.TextField(verbose_name="내용")
    position = models.PositiveIntegerField(default=0, verbose_name="표시 순서")
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='created_meeting_service_records', verbose_name="입력한 사람",
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")

    def __str__(self):
        return f'{self.week_start}: {self.content[:30]}'

    class Meta:
        verbose_name = "회의 서비스 기록"
        verbose_name_plural = "회의 서비스 기록"
        ordering = ['id']
        indexes = [models.Index(fields=['week_start', 'owner'], name='meeting_service_week_idx')]


class MeetingMovementOverride(models.Model):
    """아침회의 "활동" 장면을 손으로 고친 것(주마다). 고객의 실제 파이프라인 단계는 건드리지 않는다.

    자동 분류(단계 변경 기록)가 틀린 건을 다른 칸으로 옮기거나(group), 숨기거나(hidden),
    기록에 없는 건을 직접 넣는다(자동 목록에 없던 고객 + group).
    """

    GROUP_WON = 'won'
    GROUP_ADVANCED = 'advanced'
    GROUP_REGRESSED = 'regressed'
    GROUP_LOST = 'lost'
    GROUP_CREATED = 'created'
    GROUP_HIDDEN = 'hidden'
    GROUP_CHOICES = [
        (GROUP_WON, '수주'), (GROUP_ADVANCED, '전진'), (GROUP_REGRESSED, '후퇴'),
        (GROUP_LOST, '실주'), (GROUP_CREATED, '신규'), (GROUP_HIDDEN, '숨김'),
    ]

    week_start = models.DateField(verbose_name="기준 주(월요일)")
    followup = models.ForeignKey(
        FollowUp, on_delete=models.CASCADE, related_name='meeting_movement_overrides', verbose_name="고객",
    )
    group = models.CharField(max_length=12, choices=GROUP_CHOICES, verbose_name="칸")
    # 고객당 기본 카드('') + 견적이 따로 나올 때의 견적 카드('quote')
    card = models.CharField(max_length=10, blank=True, default='', verbose_name="카드")
    created_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='meeting_movement_overrides', verbose_name="고친 사람",
    )
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        return f'{self.week_start} {self.followup_id} → {self.group}'

    class Meta:
        verbose_name = "회의 활동 수정"
        verbose_name_plural = "회의 활동 수정"
        constraints = [
            models.UniqueConstraint(fields=['week_start', 'followup', 'card'], name='meeting_movement_override_card_unique'),
        ]


# 영업 기회 추적 (OpportunityTracking) 모델
class OpportunityTracking(models.Model):
    followup = models.ForeignKey(FollowUp, on_delete=models.CASCADE, related_name='opportunities', verbose_name="관련 고객")
    
    # 영업 기회 제목 (구분용)
    title = models.CharField(max_length=200, blank=True, null=True, verbose_name="영업 기회 제목", help_text="예: '장비 A 구매', '소모품 정기 공급' 등")
    
    # 라벨 (분류용)
    label = models.ForeignKey(OpportunityLabel, on_delete=models.SET_NULL, null=True, blank=True, related_name='opportunities', verbose_name="라벨")
    
    # 현재 상태
    current_stage = models.CharField(max_length=20, choices=FunnelStage.STAGE_CHOICES, default='lead', verbose_name="현재 단계")
    stage_entry_date = models.DateField(auto_now_add=True, verbose_name="단계 진입일")
    
    # 예측 데이터
    expected_revenue = models.DecimalField(max_digits=15, decimal_places=0, default=0, verbose_name="예상 매출")
    weighted_revenue = models.DecimalField(max_digits=15, decimal_places=0, default=0, verbose_name="가중 매출")
    probability = models.IntegerField(default=50, verbose_name="성공 확률(%)")
    expected_close_date = models.DateField(null=True, blank=True, verbose_name="예상 계약일")
    
    # 수주 추적
    backlog_amount = models.DecimalField(max_digits=15, decimal_places=0, default=0, verbose_name="수주 금액", help_text="예정된 일정의 총 매출액")
    
    # 단계 이력 (JSON)
    stage_history = models.JSONField(default=list, verbose_name="단계 이력")
    
    # 통계
    total_quotes_sent = models.IntegerField(default=0, verbose_name="발송 견적 수")
    total_meetings = models.IntegerField(default=0, verbose_name="총 미팅 수")
    avg_response_time_hours = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="평균 응답 시간(시간)")
    
    # 결과
    won_date = models.DateField(null=True, blank=True, verbose_name="수주일")
    lost_date = models.DateField(null=True, blank=True, verbose_name="실주일")
    lost_reason = models.TextField(blank=True, null=True, verbose_name="실주 사유")
    actual_revenue = models.DecimalField(max_digits=15, decimal_places=0, null=True, blank=True, verbose_name="실제 매출")
    
    # 타임스탬프
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")
    
    def save(self, *args, **kwargs):
        """저장 시 수주/실주 확정되면 고객 등급 자동 갱신"""
        old_stage = None
        if self.pk:
            old_instance = OpportunityTracking.objects.filter(pk=self.pk).first()
            if old_instance:
                old_stage = old_instance.current_stage
        
        super().save(*args, **kwargs)
        
        # 수주 또는 실주로 전환된 경우 고객 등급 갱신
        if old_stage != self.current_stage and self.current_stage in ['won', 'lost']:
            try:
                self.followup.calculate_customer_grade()
            except Exception as e:
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"고객 등급 자동 갱신 실패 (Opportunity {self.id}): {e}")
    
    def update_stage(self, new_stage):
        """단계 업데이트 및 이력 기록 (중간 단계 자동 채움)"""
        from datetime import date
        
        # 단계 순서 정의 (협상 단계 제거, lost 추가)
        stage_order = ['lead', 'contact', 'quote', 'closing', 'won', 'lost', 'quote_lost']
        
        try:
            current_index = stage_order.index(self.current_stage)
            new_index = stage_order.index(new_stage)
        except ValueError:
            # 잘못된 단계명이면 그냥 업데이트
            current_index = -1
            new_index = -1
        
        # 현재 단계 종료 처리
        if self.stage_history:
            for history in reversed(self.stage_history):
                if history.get('stage') == self.current_stage and not history.get('exited'):
                    history['exited'] = date.today().isoformat()
                    break
        
        # 중간 단계를 건너뛰는 경우 (정방향만), 자동으로 중간 단계 추가
        if current_index != -1 and new_index != -1 and new_index > current_index + 1:
            # 건너뛴 중간 단계들을 모두 추가 (won, lost, quote_lost 제외)
            for i in range(current_index + 1, new_index):
                skipped_stage = stage_order[i]
                if skipped_stage not in ['won', 'lost', 'quote_lost']:  # 종료 단계는 건너뛰지 않음
                    self.stage_history.append({
                        'stage': skipped_stage,
                        'entered': date.today().isoformat(),
                        'exited': date.today().isoformat(),
                        'note': '자동 추가됨 (단계 건너뛰기)'
                    })
        
        # 새 단계 추가
        self.stage_history.append({
            'stage': new_stage,
            'entered': date.today().isoformat(),
            'exited': None
        })
        
        # 단계 정보 업데이트
        self.current_stage = new_stage
        self.stage_entry_date = date.today()
        
        # 단계별 기본 확률 설정
        try:
            stage_obj = FunnelStage.objects.get(name=new_stage)
            self.probability = stage_obj.default_probability
        except FunnelStage.DoesNotExist:
            pass
        
        self.save()
    
    def update_revenue_amounts(self):
        """관련 일정들로부터 수주 금액과 실제 매출 계산"""
        from decimal import Decimal
        from django.db.models import Sum
        
        # backlog_amount: closing 단계일 때만 예정된 납품 일정들의 DeliveryItem 합계
        # (won 단계에서는 이미 실제 매출로 전환되므로 backlog에 포함 안 함)
        if self.current_stage == 'closing':
            from .models import DeliveryItem
            
            # 예정된(scheduled) 납품 일정만 조회
            backlog_schedules = self.schedules.filter(
                status='scheduled',
                activity_type='delivery'
            )
            
            # DeliveryItem의 total_price 합산
            backlog_total = DeliveryItem.objects.filter(
                schedule__in=backlog_schedules
            ).aggregate(total=Sum('total_price'))['total'] or Decimal('0')
            
            self.backlog_amount = backlog_total
        else:
            # closing이 아닌 단계에서는 backlog_amount를 0으로 설정
            self.backlog_amount = Decimal('0')
        
        # 실제 매출: won 단계이고 완료됨(completed) 상태의 납품 일정들의 DeliveryItem 총액
        if self.current_stage == 'won':
            from .models import DeliveryItem
            completed_schedules = self.schedules.filter(
                status='completed',
                activity_type='delivery'
            )
            
            # DeliveryItem에서 실제 납품 금액 계산
            delivery_total = DeliveryItem.objects.filter(
                schedule__in=completed_schedules
            ).aggregate(total=Sum('total_price'))['total'] or Decimal('0')
            
            # expected_revenue가 있으면 그것도 고려
            schedule_revenue = sum(
                s.expected_revenue for s in completed_schedules if s.expected_revenue
            ) or Decimal('0')
            
            # 둘 중 큰 값 사용 (DeliveryItem이 더 정확함)
            self.actual_revenue = delivery_total if delivery_total > 0 else schedule_revenue
        else:
            # won 단계가 아니면 actual_revenue는 None
            self.actual_revenue = None
        
        self.save()
    
    def save(self, *args, **kwargs):
        """저장 시 가중 매출 자동 계산 및 고객 등급 갱신"""
        self.probability = normalize_probability_to_five(self.probability)
        if self.probability is None:
            self.probability = 0
        
        # 가중 매출 계산: 예상 매출 × (확률 / 100)
        if self.expected_revenue and self.probability is not None:
            self.weighted_revenue = self.expected_revenue * (Decimal(str(self.probability)) / Decimal('100'))
        else:
            self.weighted_revenue = 0
        
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        # 수주(won) 또는 실주(lost) 단계로 변경된 경우 고객 등급 재계산
        if not is_new and self.current_stage in ['won', 'lost', 'quote_lost']:
            try:
                self.followup.calculate_customer_grade()
            except Exception as e:
                # 등급 계산 실패해도 저장은 진행
                import logging
                logger = logging.getLogger(__name__)
                logger.error(f"Failed to calculate customer grade for followup {self.followup.id}: {e}")
    
    def __str__(self):
        if self.title:
            return f"{self.followup.customer_name} - {self.title} ({self.get_current_stage_display()})"
        return f"{self.followup.customer_name} - {self.get_current_stage_display()}"
    
    class Meta:
        verbose_name = "영업 기회"
        verbose_name_plural = "영업 기회 목록"


# 선결제 (Prepayment) 모델
class Prepayment(models.Model):
    PAYMENT_METHOD_CHOICES = [
        ('cash', '현금'),
        ('transfer', '계좌이체'),
        ('card', '카드'),
    ]
    
    STATUS_CHOICES = [
        ('active', '활성'),
        ('depleted', '소진'),
        ('cancelled', '취소'),
    ]
    
    department = models.ForeignKey(
        Department,
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name='prepayments',
        verbose_name="계정/부서",
        help_text="선결제를 소유하는 부서/연구실 계정입니다. 기존 담당자 연결은 호환용으로 유지합니다.",
    )
    customer = models.ForeignKey(FollowUp, on_delete=models.CASCADE, related_name='prepayments', verbose_name="고객")
    company = models.ForeignKey(Company, on_delete=models.CASCADE, verbose_name="업체/학교")
    amount = models.DecimalField(max_digits=12, decimal_places=0, verbose_name="선결제 금액")
    balance = models.DecimalField(max_digits=12, decimal_places=0, verbose_name="잔액")
    payment_date = models.DateField(verbose_name="입금 날짜")
    payment_method = models.CharField(max_length=20, choices=PAYMENT_METHOD_CHOICES, default='transfer', verbose_name="입금 방법")
    payer_name = models.CharField(max_length=100, blank=True, verbose_name="입금자명")
    memo = models.TextField(blank=True, verbose_name="메모")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active', verbose_name="상태")
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="등록자")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="등록일시")
    cancelled_at = models.DateTimeField(null=True, blank=True, verbose_name="취소일시")
    cancel_reason = models.TextField(blank=True, verbose_name="취소 사유")
    
    def __str__(self):
        account_name = ''
        if self.department_id:
            account_name = self.department.name
        elif self.customer_id:
            account_name = self.customer.customer_name or str(self.customer)
        return f"{account_name or '선결제'} - {self.payment_date} ({self.balance:,}원)"
    
    class Meta:
        verbose_name = "선결제"
        verbose_name_plural = "선결제 목록"
        ordering = ['-payment_date', '-created_at']
        indexes = [
            models.Index(fields=['created_by', 'payment_date'], name='prepay_user_date_idx'),
            models.Index(fields=['created_by', 'status'], name='prepay_user_status_idx'),
            models.Index(fields=['created_by', 'status', '-payment_date', '-created_at'], name='prepay_user_status_date_idx'),
            models.Index(fields=['department', 'created_by', 'payment_date'], name='prepay_dept_user_date_idx'),
            models.Index(fields=['department', 'status'], name='prepay_dept_status_idx'),
        ]


# 선결제 사용 내역 (PrepaymentUsage) 모델
class PrepaymentUsage(models.Model):
    prepayment = models.ForeignKey(Prepayment, on_delete=models.CASCADE, related_name='usages', verbose_name="선결제")
    schedule = models.ForeignKey(Schedule, on_delete=models.CASCADE, null=True, blank=True, related_name='prepayment_usages', verbose_name="납품 일정")
    schedule_item = models.ForeignKey(DeliveryItem, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="납품 품목")
    product_name = models.CharField(max_length=200, verbose_name="품목명")
    quantity = models.IntegerField(default=1, verbose_name="수량")
    amount = models.DecimalField(max_digits=12, decimal_places=0, verbose_name="차감 금액")
    remaining_balance = models.DecimalField(max_digits=12, decimal_places=0, verbose_name="사용 후 잔액")
    used_at = models.DateTimeField(auto_now_add=True, verbose_name="사용 일시")
    memo = models.TextField(blank=True, verbose_name="메모")
    
    def __str__(self):
        customer = self.prepayment.customer if self.prepayment_id and self.prepayment.customer_id else None
        customer_name = customer.customer_name if customer else str(self.prepayment)
        return f"{customer_name} - {self.product_name} ({self.amount:,}원)"
    
    class Meta:
        verbose_name = "선결제 사용 내역"
        verbose_name_plural = "선결제 사용 내역 목록"
        ordering = ['-used_at']


class PrepaymentLedgerEntry(models.Model):
    """계정 기준 선결제 원장 이벤트."""

    ENTRY_DEPOSIT = 'deposit'
    ENTRY_DELIVERY_DEDUCTION = 'delivery_deduction'
    ENTRY_ADJUSTMENT = 'adjustment'
    ENTRY_TRANSFER = 'transfer'
    ENTRY_CANCELLATION = 'cancellation'
    ENTRY_RESTORE = 'restore'
    ENTRY_DELETION = 'deletion'
    ENTRY_CHOICES = [
        (ENTRY_DEPOSIT, '등록'),
        (ENTRY_DELIVERY_DEDUCTION, '납품 차감'),
        (ENTRY_ADJUSTMENT, '조정'),
        (ENTRY_TRANSFER, '이관'),
        (ENTRY_CANCELLATION, '취소'),
        (ENTRY_RESTORE, '차감 복구'),
        (ENTRY_DELETION, '삭제'),
    ]

    prepayment = models.ForeignKey(
        Prepayment,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ledger_entries',
        verbose_name="선결제",
    )
    department = models.ForeignKey(
        Department,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='prepayment_ledger_entries',
        verbose_name="계정/부서",
    )
    customer = models.ForeignKey(
        FollowUp,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='prepayment_ledger_entries',
        verbose_name="담당자",
    )
    schedule = models.ForeignKey(
        Schedule,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='prepayment_ledger_entries',
        verbose_name="납품 일정",
    )
    usage = models.ForeignKey(
        PrepaymentUsage,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='ledger_entries',
        verbose_name="차감 내역",
    )
    entry_type = models.CharField(max_length=32, choices=ENTRY_CHOICES, verbose_name="이벤트 유형")
    amount = models.DecimalField(max_digits=12, decimal_places=0, default=0, verbose_name="금액")
    balance_before = models.DecimalField(max_digits=12, decimal_places=0, null=True, blank=True, verbose_name="이전 잔액")
    balance_after = models.DecimalField(max_digits=12, decimal_places=0, null=True, blank=True, verbose_name="이후 잔액")
    actor = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='prepayment_ledger_entries',
        verbose_name="처리자",
    )
    target_user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='received_prepayment_ledger_entries',
        verbose_name="대상 담당자",
    )
    memo = models.TextField(blank=True, verbose_name="메모")
    metadata = models.JSONField(default=dict, blank=True, verbose_name="추가 정보")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="기록일시")

    def __str__(self):
        label = self.get_entry_type_display()
        account = self.department.name if self.department_id else '계정 미지정'
        return f"{account} - {label} ({self.amount:,}원)"

    class Meta:
        verbose_name = "선결제 원장 이벤트"
        verbose_name_plural = "선결제 원장 이벤트 목록"
        ordering = ['-created_at', '-id']
        indexes = [
            models.Index(fields=['prepayment', '-created_at'], name='prepay_log_prepay_created_idx'),
            models.Index(fields=['department', '-created_at'], name='prepay_log_dept_created_idx'),
            models.Index(fields=['actor', '-created_at'], name='prepay_log_actor_created_idx'),
            models.Index(fields=['entry_type', '-created_at'], name='prepay_log_type_created_idx'),
        ]


# 개인 일정 (PersonalSchedule) 모델 - 팔로우업 없는 일반 일정
class PersonalSchedule(models.Model):
    """
    팔로우업과 연결되지 않은 개인 일정
    - 일정 제목과 내용만 기록
    - History를 통해 댓글(메모) 작성 가능
    - 캘린더에 회색으로 표시
    """
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="담당자", related_name='personal_schedules')
    company = models.ForeignKey(UserCompany, on_delete=models.CASCADE, null=True, blank=True, verbose_name="소속 회사")
    title = models.CharField(max_length=200, verbose_name="일정 제목")
    content = models.TextField(blank=True, null=True, verbose_name="일정 내용")
    schedule_date = models.DateField(verbose_name="일정 날짜")
    schedule_time = models.TimeField(verbose_name="일정 시간")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")
    
    def __str__(self):
        return f"{self.title} ({self.schedule_date} {self.schedule_time.strftime('%H:%M')})"
    
    class Meta:
        verbose_name = "개인 일정"
        verbose_name_plural = "개인 일정 목록"
        ordering = ['-schedule_date', '-schedule_time']
        indexes = [
            models.Index(fields=['user', 'schedule_date', 'schedule_time'], name='pers_user_date_time_idx'),
        ]


# 서류 템플릿 (DocumentTemplate) 모델 - 회사별 견적서/거래명세서 등
class DocumentTemplate(models.Model):
    """
    회사별 서류 템플릿 관리
    - 견적서, 거래명세서 등의 양식을 엑셀/PDF로 업로드
    - 견적/수주 단계에서 다운로드 가능
    - 향후 이메일 발송 기능에도 사용
    """
    DOCUMENT_TYPE_CHOICES = [
        ('quotation', '견적서'),
        ('transaction_statement', '거래명세서'),
        ('delivery_note', '납품서'),
    ]
    
    company = models.ForeignKey(
        UserCompany, 
        on_delete=models.CASCADE, 
        related_name='document_templates',
        verbose_name="소속 회사"
    )
    document_type = models.CharField(
        max_length=50, 
        choices=DOCUMENT_TYPE_CHOICES,
        verbose_name="서류 종류"
    )
    name = models.CharField(max_length=200, verbose_name="서류명")
    file = models.FileField(
        upload_to='document_templates/%Y/',
        verbose_name="파일"
    )
    file_type = models.CharField(
        max_length=10,
        choices=[('xlsx', 'Excel'), ('pdf', 'PDF')],
        verbose_name="파일 형식"
    )
    description = models.TextField(blank=True, verbose_name="설명")
    is_active = models.BooleanField(default=True, verbose_name="활성 여부")
    is_default = models.BooleanField(default=False, verbose_name="기본 템플릿 여부")
    
    # 이메일 발송용 필드 (향후 사용)
    email_subject_template = models.CharField(
        max_length=200, 
        blank=True,
        verbose_name="이메일 제목 템플릿",
        help_text="예: {customer_name}님께 {document_type} 발송"
    )
    email_body_template = models.TextField(
        blank=True,
        verbose_name="이메일 본문 템플릿",
        help_text="향후 이메일 발송 시 사용될 본문 템플릿"
    )
    
    created_by = models.ForeignKey(
        User, 
        on_delete=models.SET_NULL, 
        null=True,
        verbose_name="생성자"
    )
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")
    
    def __str__(self):
        return f"{self.company.name} - {self.get_document_type_display()} - {self.name}"
    
    def save(self, *args, **kwargs):
        # 같은 회사의 같은 document_type에서 기본 템플릿은 하나만
        if self.is_default:
            DocumentTemplate.objects.filter(
                company=self.company,
                document_type=self.document_type,
                is_default=True
            ).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)
    
    class Meta:
        verbose_name = "서류 템플릿"
        verbose_name_plural = "서류 템플릿 목록"
        ordering = ['-is_default', '-created_at']
        # unique_together 제거 - 같은 이름으로 여러 버전 등록 가능


# 이메일 발송 로그 (EmailLog) 모델 - Gmail 연동
class EmailLog(models.Model):
    """
    이메일 발송/수신 기록
    - Gmail API 또는 IMAP/SMTP를 통한 이메일 발송/수신 기록
    - 일정 또는 팔로우업과 연결
    - 스레드 추적 기능
    """
    STATUS_CHOICES = [
        ('pending', '발송 대기'),
        ('sent', '발송 완료'),
        ('received', '수신'),
        ('failed', '발송 실패'),
    ]
    
    TYPE_CHOICES = [
        ('sent', '발신'),
        ('received', '수신'),
    ]
    
    PROVIDER_CHOICES = [
        ('gmail', 'Gmail API'),
        ('imap', 'IMAP'),
        ('smtp', 'SMTP'),
    ]
    
    # 기본 정보
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, verbose_name="사용자", db_index=True)
    provider = models.CharField(max_length=20, choices=PROVIDER_CHOICES, default='gmail', verbose_name="이메일 제공자")
    
    # 메시지 ID (Gmail 또는 IMAP)
    message_id = models.CharField(max_length=500, blank=True, verbose_name="메시지 ID", db_index=True, help_text="Gmail Message-ID 또는 IMAP Message-ID")
    thread_id = models.CharField(max_length=500, blank=True, verbose_name="스레드 ID", db_index=True, help_text="이메일 스레드 추적용")
    
    # Gmail 전용 (하위 호환성)
    gmail_message_id = models.CharField(max_length=255, blank=True, verbose_name="Gmail 메시지 ID", db_index=True)
    gmail_thread_id = models.CharField(max_length=255, blank=True, verbose_name="Gmail 스레드 ID", db_index=True)
    
    email_type = models.CharField(max_length=20, choices=TYPE_CHOICES, default='sent', verbose_name="메일 타입")
    is_sent = models.BooleanField(default=False, verbose_name="발신 여부", help_text="True=발신, False=수신")
    
    # 발신/수신 정보
    from_email = models.EmailField(blank=True, verbose_name="발신자 이메일")
    from_name = models.CharField(max_length=200, blank=True, verbose_name="발신자명")
    to_email = models.EmailField(blank=True, verbose_name="수신자 이메일")
    to_name = models.CharField(max_length=200, blank=True, verbose_name="수신자명")
    
    # 하위 호환성 (기존 필드 유지)
    sender = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='sent_emails',
        verbose_name="발신자 (CRM 사용자)"
    )
    sender_email = models.EmailField(blank=True, verbose_name="발신자 이메일 주소 (deprecated)")
    recipient_email = models.EmailField(blank=True, verbose_name="수신자 이메일 (deprecated)")
    recipient_name = models.CharField(max_length=100, blank=True, verbose_name="수신자명 (deprecated)")
    
    # CC, BCC
    cc_emails = models.TextField(blank=True, verbose_name="참조 (CC)", help_text="쉼표로 구분")
    bcc_emails = models.TextField(blank=True, verbose_name="숨은 참조 (BCC)", help_text="쉼표로 구분")
    
    subject = models.CharField(max_length=500, verbose_name="제목")
    body = models.TextField(verbose_name="본문")
    body_html = models.TextField(blank=True, verbose_name="HTML 본문")
    
    # 첨부 서류
    document_template = models.ForeignKey(
        DocumentTemplate,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="첨부 서류 템플릿"
    )
    attachment = models.FileField(
        upload_to='email_attachments/%Y/%m/',
        blank=True,
        null=True,
        verbose_name="첨부 파일"
    )
    
    # 첨부파일 정보 (JSON 형식: [{'filename': str, 'size': int, 'mimetype': str}, ...])
    attachments_info = models.JSONField(
        default=list,
        blank=True,
        verbose_name="첨부파일 목록"
    )
    
    # 연결 정보
    followup = models.ForeignKey(
        'FollowUp',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='emails',
        verbose_name="관련 팔로우업"
    )
    schedule = models.ForeignKey(
        'Schedule',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='emails',
        verbose_name="관련 일정"
    )
    
    # 답장 관계
    in_reply_to = models.ForeignKey(
        'self',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='replies',
        verbose_name="답장 대상 메일"
    )
    
    # 명함
    business_card = models.ForeignKey(
        'BusinessCard',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="사용된 명함"
    )
    
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending',
        verbose_name="발송 상태"
    )
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name="발송 일시", db_index=True)
    received_at = models.DateTimeField(null=True, blank=True, verbose_name="수신 일시", db_index=True)
    error_message = models.TextField(blank=True, verbose_name="오류 메시지")
    
    # 읽음 여부 (수신 메일의 경우)
    is_read = models.BooleanField(default=False, verbose_name="읽음 여부")
    
    # 메일 상태 플래그
    is_starred = models.BooleanField(default=False, verbose_name="중요 표시", db_index=True)
    is_archived = models.BooleanField(default=False, verbose_name="보관됨", db_index=True)
    is_trashed = models.BooleanField(default=False, verbose_name="휴지통", db_index=True)
    trashed_at = models.DateTimeField(null=True, blank=True, verbose_name="삭제 일시")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")
    
    def __str__(self):
        type_str = "발신" if self.email_type == 'sent' else "수신"
        return f"[{type_str}] {self.subject} → {self.recipient_email}"
    
    class Meta:
        verbose_name = "이메일"
        verbose_name_plural = "이메일 목록"
        ordering = ['-sent_at', '-received_at', '-created_at']
        indexes = [
            models.Index(fields=['-sent_at', '-received_at']),
            models.Index(fields=['gmail_thread_id']),
        ]


class ScheduledEmail(models.Model):
    """발송 예정 메일 큐."""
    STATUS_CHOICES = [
        ('pending', '예약 대기'),
        ('sending', '발송 중'),
        ('sent', '발송 완료'),
        ('failed', '발송 실패'),
        ('cancelled', '예약 취소'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='scheduled_emails', verbose_name="예약자", db_index=True)
    provider = models.CharField(max_length=20, choices=EmailLog.PROVIDER_CHOICES, default='gmail', verbose_name="이메일 제공자")
    sender_email = models.EmailField(blank=True, verbose_name="발신자 이메일")
    to_email = models.EmailField(verbose_name="수신자 이메일")
    cc_emails = models.TextField(blank=True, verbose_name="참조 (CC)", help_text="쉼표로 구분")
    bcc_emails = models.TextField(blank=True, verbose_name="숨은 참조 (BCC)", help_text="쉼표로 구분")
    subject = models.CharField(max_length=500, verbose_name="제목")
    body = models.TextField(verbose_name="본문")
    body_html = models.TextField(blank=True, verbose_name="HTML 본문")

    followup = models.ForeignKey(
        'FollowUp',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='scheduled_emails',
        verbose_name="관련 팔로우업",
    )
    schedule = models.ForeignKey(
        'Schedule',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='scheduled_emails',
        verbose_name="관련 일정",
    )
    reply_to = models.ForeignKey(
        'EmailLog',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='scheduled_replies',
        verbose_name="답장 대상 메일",
    )
    business_card = models.ForeignKey(
        'BusinessCard',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="사용된 명함",
    )
    sent_email = models.OneToOneField(
        'EmailLog',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='scheduled_source',
        verbose_name="발송 완료 메일",
    )

    scheduled_at = models.DateTimeField(verbose_name="예약 발송 일시", db_index=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name="상태", db_index=True)
    attempt_count = models.PositiveIntegerField(default=0, verbose_name="발송 시도 횟수")
    last_attempt_at = models.DateTimeField(null=True, blank=True, verbose_name="마지막 시도 일시")
    sent_at = models.DateTimeField(null=True, blank=True, verbose_name="실제 발송 일시", db_index=True)
    error_message = models.TextField(blank=True, verbose_name="오류 메시지")
    metadata = models.JSONField(default=dict, blank=True, verbose_name="예약 메타데이터")

    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        return f"[{self.get_status_display()}] {self.subject} → {self.to_email}"

    class Meta:
        verbose_name = "예약 메일"
        verbose_name_plural = "예약 메일 목록"
        ordering = ['scheduled_at', 'created_at']
        indexes = [
            models.Index(fields=['status', 'scheduled_at']),
            models.Index(fields=['user', 'status', 'scheduled_at']),
        ]


class ScheduledEmailAttachment(models.Model):
    """예약 메일 첨부파일."""
    scheduled_email = models.ForeignKey(
        ScheduledEmail,
        on_delete=models.CASCADE,
        related_name='attachments',
        verbose_name="예약 메일",
    )
    file = models.FileField(upload_to='scheduled_email_attachments/%Y/%m/', verbose_name="첨부 파일")
    filename = models.CharField(max_length=255, verbose_name="파일명")
    mimetype = models.CharField(max_length=255, default='application/octet-stream', verbose_name="MIME 타입")
    size = models.PositiveIntegerField(default=0, verbose_name="파일 크기")
    metadata = models.JSONField(default=dict, blank=True, verbose_name="첨부 메타데이터")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")

    def __str__(self):
        return self.filename

    class Meta:
        verbose_name = "예약 메일 첨부파일"
        verbose_name_plural = "예약 메일 첨부파일 목록"
        ordering = ['id']


# 명함 관리 (BusinessCard) 모델
class BusinessCard(models.Model):
    """
    이메일 서명용 명함 관리
    - 사용자별로 여러 명함 생성 가능
    - 기본 명함 설정 기능
    - 이메일 발송 시 하단에 자동 삽입
    """
    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        related_name='business_cards',
        verbose_name="소유자"
    )
    
    name = models.CharField(max_length=100, verbose_name="명함 이름", help_text="예: 기본 명함, 영문 명함")
    
    # 명함 정보
    full_name = models.CharField(max_length=100, verbose_name="이름")
    title = models.CharField(max_length=100, blank=True, verbose_name="직책")
    company_name = models.CharField(max_length=200, verbose_name="회사명")
    department = models.CharField(max_length=100, blank=True, verbose_name="부서")
    
    # 연락처
    phone = models.CharField(max_length=50, blank=True, verbose_name="전화번호")
    mobile = models.CharField(max_length=50, blank=True, verbose_name="휴대폰")
    email = models.EmailField(verbose_name="이메일")
    
    # 주소 및 웹사이트
    address = models.CharField(max_length=300, blank=True, verbose_name="주소")
    website = models.URLField(blank=True, verbose_name="웹사이트")
    
    # 추가 정보
    fax = models.CharField(max_length=50, blank=True, verbose_name="팩스")
    logo = models.ImageField(upload_to='business_card_logos/%Y/', blank=True, null=True, verbose_name="로고")
    logo_url = models.URLField(blank=True, verbose_name="로고 이미지 URL", help_text="로고를 클릭했을 때 이동할 URL")
    logo_link_url = models.URLField(blank=True, verbose_name="로고 링크 URL", help_text="로고를 클릭했을 때 이동할 URL")
    
    # HTML 서명
    signature_html = models.TextField(blank=True, verbose_name="HTML 서명", help_text="커스텀 HTML 서명")
    
    # 기본 명함 설정
    is_default = models.BooleanField(default=False, verbose_name="기본 명함")
    is_active = models.BooleanField(default=True, verbose_name="활성 여부")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")
    
    def __str__(self):
        return f"{self.user.username} - {self.name}"
    
    def save(self, *args, **kwargs):
        # 같은 사용자의 기본 명함은 하나만
        if self.is_default:
            BusinessCard.objects.filter(
                user=self.user,
                is_default=True
            ).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)
    
    def generate_signature(self, request=None):
        """HTML 서명 자동 생성"""
        if self.signature_html:
            return self.signature_html
        
        # 로고 HTML 생성
        logo_html = ''
        if self.logo or self.logo_url:
            # 로고 URL 생성 (절대 URL로 변환)
            if self.logo:
                logo_src = self.logo.url
                # request가 있으면 절대 URL로 변환
                if request:
                    logo_src = request.build_absolute_uri(logo_src)
                else:
                    # request가 없으면 settings에서 도메인 가져오기
                    from django.conf import settings
                    base_url = getattr(settings, 'SITE_DOMAIN', 'http://127.0.0.1:8000')
                    logo_src = base_url + logo_src
            else:
                logo_src = self.logo_url
            
            logo_img = f'<img src="{logo_src}" alt="{self.company_name} 로고" style="max-width: 150px; max-height: 60px; margin-bottom: 3px;">'
            
            if self.logo_link_url:
                logo_html = f'<a href="{self.logo_link_url}" target="_blank" style="display: inline-block;">{logo_img}</a>'
            else:
                logo_html = logo_img
        
        signature = f"""
        <div style="font-family: Arial, sans-serif; font-size: 12px; color: #333; line-height: 1.2;">
            {f'<div style="margin-bottom: 2px;">{logo_html}</div>' if logo_html else ''}
            <p style="margin: 0; padding: 0;">
                <strong style="font-size: 14px;">{self.full_name}</strong>
                {f' | {self.title}' if self.title else ''}
            </p>
            <p style="margin: 1px 0 0 0; padding: 0; color: #666;">
                {self.company_name}
                {f' | {self.department}' if self.department else ''}
            </p>
            <p style="margin: 1px 0 0 0; padding: 0; color: #666;">
                {f'전화: {self.phone} | ' if self.phone else ''}
                {f'휴대폰: {self.mobile} | ' if self.mobile else ''}
                이메일: <a href="mailto:{self.email}" style="color: #0066cc; text-decoration: none;">{self.email}</a>
            </p>
            {f'<p style="margin: 1px 0 0 0; padding: 0; color: #666;">{self.address}</p>' if self.address else ''}
            {f'<p style="margin: 1px 0 0 0; padding: 0;"><a href="{self.website}" style="color: #0066cc; text-decoration: none;">{self.website}</a></p>' if self.website else ''}
        </div>
        """
        return signature
    
    class Meta:
        verbose_name = "명함"
        verbose_name_plural = "명함 목록"
        ordering = ['-is_default', '-created_at']


# 서류 생성 로그 (DocumentGenerationLog) 모델
class DocumentGenerationLog(models.Model):
    """
    서류 생성(다운로드) 기록
    - 견적서, 거래명세서 등 서류 생성 시마다 로그 저장
    - 날짜별 거래번호 순서를 추적하기 위해 사용
    """
    company = models.ForeignKey(
        UserCompany,
        on_delete=models.CASCADE,
        related_name='document_logs',
        verbose_name="소속 회사"
    )
    document_type = models.CharField(
        max_length=50,
        choices=DocumentTemplate.DOCUMENT_TYPE_CHOICES,
        verbose_name="서류 종류"
    )
    schedule = models.ForeignKey(
        'Schedule',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="관련 일정"
    )
    user = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        verbose_name="생성자"
    )
    transaction_number = models.CharField(max_length=50, verbose_name="거래번호")
    output_format = models.CharField(
        max_length=10,
        choices=[('pdf', 'PDF'), ('xlsx', 'Excel')],
        verbose_name="출력 형식"
    )
    file = models.FileField(
        upload_to='generated_documents/%Y/%m/',
        max_length=255,
        blank=True,
        null=True,
        verbose_name="생성 파일"
    )
    filename = models.CharField(max_length=255, blank=True, verbose_name="파일명")
    file_size = models.PositiveIntegerField(default=0, verbose_name="파일 크기 (bytes)")
    quote_group = models.CharField(max_length=100, blank=True, default='', verbose_name="견적서 구분")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일", db_index=True)
    
    def __str__(self):
        return f"{self.transaction_number} - {self.get_document_type_display()}"
    
    class Meta:
        verbose_name = "서류 생성 로그"
        verbose_name_plural = "서류 생성 로그"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['company', 'created_at']),
            models.Index(fields=['document_type', 'created_at']),
        ]


# 펀넬 목표 (FunnelTarget) 모델 - 부서/연구실별 연간 매출 목표
class FunnelTarget(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="담당 영업사원", related_name='funnel_targets')
    department = models.ForeignKey(Department, on_delete=models.CASCADE, verbose_name="부서/연구실", related_name='funnel_targets')
    year = models.IntegerField(verbose_name="대상 연도")
    target_revenue = models.DecimalField(max_digits=15, decimal_places=0, default=0, verbose_name="목표 매출액")
    is_auto_added = models.BooleanField(default=True, verbose_name="자동 추가 여부",
                                         help_text="매출 기반 자동 추가(True) / 사용자 수동 추가(False)")
    note = models.TextField(blank=True, null=True, verbose_name="메모")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="생성일")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일")

    def __str__(self):
        return f"{self.department} - {self.year}년 목표: {self.target_revenue:,}원"

    class Meta:
        verbose_name = "펀넬 목표"
        verbose_name_plural = "펀넬 목표 목록"
        unique_together = ['user', 'department', 'year']
        ordering = ['-year', 'department__company__name', 'department__name']
        indexes = [
            models.Index(fields=['user', 'year']),
            models.Index(fields=['department', 'year']),
        ]


class WeeklyReport(models.Model):
    """주간보고 모델"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='weekly_reports', verbose_name="작성자")
    week_start = models.DateField(verbose_name="주 시작일 (월요일)")
    week_end = models.DateField(verbose_name="주 종료일 (금요일)")
    title = models.CharField(max_length=200, verbose_name="보고서 제목")
    activity_notes = models.TextField(blank=True, verbose_name="영업 활동 내용")
    quote_delivery_notes = models.TextField(blank=True, verbose_name="견적/납품 내용")
    other_notes = models.TextField(blank=True, verbose_name="기타 내용")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="작성일시")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="수정일시")
    # 관리자 검토 필드
    manager_comment = models.TextField(blank=True, verbose_name="관리자 코멘트")
    reviewed_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name='reviewed_weekly_reports', verbose_name="검토 관리자"
    )
    reviewed_at = models.DateTimeField(null=True, blank=True, verbose_name="검토 완료 시각")

    class Meta:
        db_table = 'weekly_report'
        verbose_name = "주간보고"
        verbose_name_plural = "주간보고 목록"
        ordering = ['-week_start']
        unique_together = ['user', 'week_start']

    def __str__(self):
        return self.title


# ============================================================
# 세금계산서 요청 (TaxInvoiceRequest) 모델 — Phase 8.6-1
# ============================================================

class TaxInvoiceRequest(models.Model):
    """세금계산서 발행 상태 관리 모델.

    영업 담당자가 발행을 요청하고 관리자/어드민이 발행 처리/취소할 수 있는
    간단한 워크플로를 제공한다.
    """

    STATUS_CHOICES = [
        ('not_requested', '미요청'),
        ('requested',     '발행요청'),
        ('issued',        '발행완료'),
        ('cancelled',     '발행취소'),
        ('on_hold',       '보류'),
    ]

    # ── 연결 대상 ────────────────────────────────────────────────────────────
    followup = models.ForeignKey(
        FollowUp,
        on_delete=models.CASCADE,
        related_name='tax_invoice_requests',
        verbose_name="관련 거래처",
    )
    schedule = models.ForeignKey(
        Schedule,
        on_delete=models.CASCADE,
        related_name='tax_invoice_requests',
        null=True,
        blank=True,
        verbose_name="관련 납품 일정",
    )

    # ── 상태 ────────────────────────────────────────────────────────────────
    status = models.CharField(
        max_length=20,
        choices=STATUS_CHOICES,
        default='requested',
        verbose_name="상태",
        db_index=True,
    )

    # ── 금액 스냅샷 ─────────────────────────────────────────────────────────
    supply_amount = models.DecimalField(
        max_digits=15, decimal_places=0,
        default=0,
        verbose_name="공급가액",
    )
    tax_amount = models.DecimalField(
        max_digits=15, decimal_places=0,
        default=0,
        verbose_name="부가세",
    )
    total_amount = models.DecimalField(
        max_digits=15, decimal_places=0,
        default=0,
        verbose_name="합계금액",
    )

    # ── 요청 정보 ────────────────────────────────────────────────────────────
    requested_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        related_name='tax_invoice_requests_made',
        verbose_name="요청자",
    )
    requested_at = models.DateTimeField(auto_now_add=True, verbose_name="요청일시")
    request_memo = models.TextField(blank=True, verbose_name="요청 메모")

    # ── 발행 처리 정보 ───────────────────────────────────────────────────────
    issued_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tax_invoices_issued',
        verbose_name="발행 처리자",
    )
    issued_at = models.DateTimeField(null=True, blank=True, verbose_name="발행 처리일시")
    issue_memo = models.TextField(blank=True, verbose_name="발행 메모")

    # ── 취소/보류 정보 ──────────────────────────────────────────────────────
    cancelled_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='tax_invoices_cancelled',
        verbose_name="취소/보류 처리자",
    )
    cancelled_at = models.DateTimeField(null=True, blank=True, verbose_name="취소/보류일시")
    cancel_reason = models.TextField(blank=True, verbose_name="취소/보류 사유")

    class Meta:
        verbose_name = "세금계산서 요청"
        verbose_name_plural = "세금계산서 요청 목록"
        ordering = ['-requested_at']
        indexes = [
            models.Index(fields=['followup', 'status']),
            models.Index(fields=['schedule', 'status']),
        ]

    def __str__(self):
        customer = (
            self.followup.customer_name or str(self.followup)
            if self.followup_id else '미지정'
        )
        return f"[{self.get_status_display()}] {customer} ({self.requested_at.strftime('%Y-%m-%d') if self.requested_at else '-'})"

    @property
    def status_badge_class(self):
        return {
            'not_requested': 'secondary',
            'requested':     'warning',
            'issued':        'success',
            'cancelled':     'danger',
            'on_hold':       'info',
        }.get(self.status, 'secondary')

