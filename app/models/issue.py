from tortoise import fields

from app.models import TimestampMixin
from app.utils.enums import IssuePriority, IssueStatus


class Issue(TimestampMixin):
    id = fields.UUIDField(primary_key=True)
    title = fields.CharField(max_length=200)
    description = fields.TextField(default="")
    status = fields.CharEnumField(IssueStatus, max_length=20, default=IssueStatus.TODO)
    priority = fields.CharEnumField(
        IssuePriority,
        max_length=20,
        default=IssuePriority.MEDIUM,
    )
    due_date = fields.DateField(null=True)
    project = fields.ForeignKeyField(
        "models.Project",
        related_name="issues",
        on_delete=fields.CASCADE,
    )
    reporter = fields.ForeignKeyField(
        "models.User",
        related_name="reported_issues",
        on_delete=fields.CASCADE,
    )
    assignee = fields.ForeignKeyField(
        "models.User",
        related_name="assigned_issues",
        on_delete=fields.SET_NULL,
        null=True,
    )
    archived = fields.BooleanField(default=False)

    activities: fields.ReverseRelation["IssueActivity"]

    class Meta:
        table = "issues"
        indexes = [
            ("project_id", "archived"),
            ("project_id", "status"),
            ("project_id", "priority"),
            ("assignee_id",),
            ("due_date",),
        ]

    def __str__(self) -> str:
        return self.title
