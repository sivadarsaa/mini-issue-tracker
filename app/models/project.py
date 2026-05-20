from tortoise import fields

from app.models import TimestampMixin


class Project(TimestampMixin):
    id = fields.UUIDField(primary_key=True)
    name = fields.CharField(max_length=120)
    description = fields.TextField(default="")
    owner = fields.ForeignKeyField(
        "models.User",
        related_name="owned_projects",
        on_delete=fields.CASCADE,
    )
    members = fields.ManyToManyField(
        "models.User",
        related_name="member_projects",
        through="project_members",
        forward_key="user_id",
        backward_key="project_id",
    )

    issues: fields.ReverseRelation["Issue"]

    class Meta:
        table = "projects"

    def __str__(self) -> str:
        return self.name
