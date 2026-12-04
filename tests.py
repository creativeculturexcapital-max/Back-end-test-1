from django.test import TestCase
from .models import Entity, Claim

class FoundationTests(TestCase):
    def test_entity_record_code_is_generated(self):
        entity = Entity.objects.create(entity_type="ORGANISATION", canonical_name="Example Studio")
        self.assertTrue(entity.record_code.startswith("CCXC-ORG-"))
        self.assertIsNotNone(entity.id)

    def test_claim_starts_unverified(self):
        entity = Entity.objects.create(entity_type="SPACE", canonical_name="Example Space")
        claim = Claim.objects.create(entity=entity, statement="Example assertion")
        self.assertEqual(claim.status, Claim.Status.SUBMITTED)
