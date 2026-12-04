import uuid
from django.conf import settings
from django.db import models

class Stamped(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    class Meta:
        abstract = True

class Market(Stamped):
    country_code = models.CharField(max_length=2, unique=True, help_text="ISO country code, e.g. NG")
    name = models.CharField(max_length=120)
    is_active = models.BooleanField(default=True)
    class Meta:
        ordering = ["name"]
    def __str__(self): return f"{self.name} ({self.country_code})"

class Entity(Stamped):
    class Type(models.TextChoices):
        PERSON="PERSON","Person"
        ORGANISATION="ORGANISATION","Organisation"
        SPACE="SPACE","Space"
        PROJECT="PROJECT","Project"
        PRODUCTION="PRODUCTION","Production"
        SECTOR="SECTOR","Sector"
        SYSTEM="SYSTEM","System"
        FUNDING="FUNDING","Funding programme"
    class Visibility(models.TextChoices):
        PUBLIC="PUBLIC","Public"
        REGISTERED="REGISTERED","Registered"
        CONTRIBUTOR="CONTRIBUTOR","Contributor"
        INTERNAL="INTERNAL","Internal"
        RESTRICTED="RESTRICTED","Restricted"
    class Verification(models.TextChoices):
        UNVERIFIED="UNVERIFIED","Unverified"
        REVIEWED="REVIEWED","Evidence reviewed"
        VERIFIED="VERIFIED","Verified"
        DISPUTED="DISPUTED","Disputed"
        SUPERSEDED="SUPERSEDED","Superseded"
        UNABLE="UNABLE","Unable to verify"
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    record_code = models.CharField(max_length=32, unique=True, blank=True)
    entity_type = models.CharField(max_length=20, choices=Type.choices)
    canonical_name = models.CharField(max_length=240, db_index=True)
    slug = models.SlugField(max_length=260, blank=True)
    description = models.TextField(blank=True)
    primary_market = models.ForeignKey(Market, null=True, blank=True, on_delete=models.PROTECT, related_name="entities")
    visibility = models.CharField(max_length=16, choices=Visibility.choices, default=Visibility.INTERNAL)
    verification_status = models.CharField(max_length=16, choices=Verification.choices, default=Verification.UNVERIFIED)
    is_archived = models.BooleanField(default=False)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="ccxc_created_entities")
    updated_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="ccxc_updated_entities")
    class Meta:
        ordering = ["canonical_name"]
        indexes = [models.Index(fields=["entity_type", "visibility"]), models.Index(fields=["verification_status", "is_archived"])]
    def save(self, *args, **kwargs):
        if not self.record_code:
            prefix = {"PERSON":"PER", "ORGANISATION":"ORG", "SPACE":"SPA", "PROJECT":"PRO", "PRODUCTION":"PRD", "SECTOR":"SEC", "SYSTEM":"SYS", "FUNDING":"FUN"}.get(self.entity_type, "ENT")
            # Human-friendly reference only; UUID is the permanent identity.
            count = Entity.objects.filter(entity_type=self.entity_type).count() + 1
            self.record_code = f"CCXC-{prefix}-{count:06d}"
        super().save(*args, **kwargs)
    def __str__(self): return f"{self.canonical_name} [{self.record_code or 'new'}]"

class Relationship(Stamped):
    class Type(models.TextChoices):
        FOUNDED="FOUNDED","Founded"
        WORKS_AT="WORKS_AT","Works at"
        OPERATES="OPERATES","Operates"
        PRODUCED="PRODUCED","Produced"
        PARTNERED="PARTNERED","Partnered with"
        FUNDED="FUNDED","Funded"
        LOCATED="LOCATED","Located in"
        CONTRIBUTED="CONTRIBUTED","Contributed to"
    source_entity = models.ForeignKey(Entity, on_delete=models.PROTECT, related_name="outgoing_links")
    relationship_type = models.CharField(max_length=20, choices=Type.choices)
    target_entity = models.ForeignKey(Entity, on_delete=models.PROTECT, related_name="incoming_links")
    evidence_note = models.TextField(blank=True)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    class Meta:
        constraints = [models.CheckConstraint(condition=~models.Q(source_entity=models.F("target_entity")), name="ccxc_no_self_link"), models.UniqueConstraint(fields=["source_entity", "relationship_type", "target_entity"], name="ccxc_unique_link")]
    def __str__(self): return f"{self.source_entity} → {self.get_relationship_type_display()} → {self.target_entity}"

class Source(Stamped):
    class Type(models.TextChoices):
        WEBSITE="WEBSITE","Website"
        DOCUMENT="DOCUMENT","Document"
        INTERVIEW="INTERVIEW","Interview"
        OFFICIAL="OFFICIAL","Official record"
        MEDIA="MEDIA","Media report"
        FIRST_HAND="FIRST_HAND","First-hand observation"
        OTHER="OTHER","Other"
    title = models.CharField(max_length=300)
    source_type = models.CharField(max_length=16, choices=Type.choices, default=Type.OTHER)
    url = models.URLField(blank=True)
    publisher_or_owner = models.CharField(max_length=240, blank=True)
    published_on = models.DateField(null=True, blank=True)
    accessed_on = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    def __str__(self): return self.title

class EntitySource(Stamped):
    entity = models.ForeignKey(Entity, on_delete=models.CASCADE, related_name="evidence_links")
    source = models.ForeignKey(Source, on_delete=models.PROTECT, related_name="entity_links")
    relevance_note = models.TextField(blank=True)
    class Meta:
        constraints = [models.UniqueConstraint(fields=["entity", "source"], name="ccxc_unique_entity_source")]
    def __str__(self): return f"{self.entity} ← {self.source}"

class Claim(Stamped):
    class Status(models.TextChoices):
        SUBMITTED="SUBMITTED","Unverified submission"
        SOURCE_IDENTIFIED="SOURCE_IDENTIFIED","Source identified"
        REVIEWED="REVIEWED","Evidence reviewed"
        VERIFIED="VERIFIED","Verified"
        DISPUTED="DISPUTED","Disputed"
        SUPERSEDED="SUPERSEDED","Superseded"
        UNABLE="UNABLE","Unable to verify"
    entity = models.ForeignKey(Entity, on_delete=models.CASCADE, related_name="claims")
    statement = models.TextField()
    source = models.ForeignKey(Source, null=True, blank=True, on_delete=models.PROTECT, related_name="claims")
    status = models.CharField(max_length=20, choices=Status.choices, default=Status.SUBMITTED)
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="ccxc_claims_reviewed")
    reviewed_at = models.DateTimeField(null=True, blank=True)
    review_note = models.TextField(blank=True)
    def __str__(self): return f"{self.entity.canonical_name}: {self.statement[:60]}"

class AuditEvent(Stamped):
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    action = models.CharField(max_length=30)
    object_type = models.CharField(max_length=100)
    object_id = models.CharField(max_length=100)
    summary = models.TextField()
    class Meta: ordering = ["-created_at"]
    def __str__(self): return f"{self.created_at} {self.action} {self.object_type}"
