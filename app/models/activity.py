from tortoise import fields
from tortoise.models import Model


class IssueActivity(Model):
    id = fields.UUIDField(primary_key=True)
    issue = fields.ForeignKeyField(
        "models.Issue",
        related_name="activities",
        on_delete=fields.CASCADE,
    )
    actor = fields.ForeignKeyField(
        "models.User",
        related_name="activities",
        on_delete=fields.CASCADE,
    )
    field = fields.CharField(max_length=50)
    old_value = fields.TextField(null=True)
    new_value = fields.TextField(null=True)
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "issue_activities"
        indexes = [("issue_id", "created_at")]

    def __str__(self) -> str:
        return f"{self.field}: {self.old_value} -> {self.new_value}"
