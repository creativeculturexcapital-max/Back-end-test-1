from django.contrib import admin
from .models import Market, Entity, Relationship, Source, EntitySource, Claim, AuditEvent
@admin.register(Market)
class MarketAdmin(admin.ModelAdmin):
    list_display = ("name", "country_code", "is_active")
    search_fields = ("name", "country_code")
@admin.register(Entity)
class EntityAdmin(admin.ModelAdmin):
    list_display = ("record_code", "canonical_name", "entity_type", "primary_market", "verification_status", "visibility", "is_archived")
    search_fields = ("record_code", "canonical_name", "description")
    list_filter = ("entity_type", "primary_market", "verification_status", "visibility", "is_archived")
    readonly_fields = ("id", "record_code", "created_at", "updated_at")
    def save_model(self, request, obj, form, change):
        if not change and not obj.created_by_id: obj.created_by = request.user
        obj.updated_by = request.user
        super().save_model(request, obj, form, change)
@admin.register(Relationship)
class RelationshipAdmin(admin.ModelAdmin):
    list_display = ("source_entity", "relationship_type", "target_entity")
    search_fields = ("source_entity__canonical_name", "target_entity__canonical_name", "evidence_note")
    list_filter = ("relationship_type",)
@admin.register(Source)
class SourceAdmin(admin.ModelAdmin):
    list_display = ("title", "source_type", "publisher_or_owner", "accessed_on")
    search_fields = ("title", "publisher_or_owner", "url")
    list_filter = ("source_type",)
@admin.register(EntitySource)
class EntitySourceAdmin(admin.ModelAdmin):
    list_display = ("entity", "source")
@admin.register(Claim)
class ClaimAdmin(admin.ModelAdmin):
    list_display = ("entity", "status", "source", "reviewed_by", "updated_at")
    search_fields = ("entity__canonical_name", "statement")
    list_filter = ("status",)
@admin.register(AuditEvent)
class AuditEventAdmin(admin.ModelAdmin):
    list_display = ("created_at", "actor", "action", "object_type", "object_id")
    readonly_fields = ("created_at", "updated_at", "actor", "action", "object_type", "object_id", "summary")
    def has_add_permission(self, request): return False
    def has_change_permission(self, request, obj=None): return False
    def has_delete_permission(self, request, obj=None): return False
