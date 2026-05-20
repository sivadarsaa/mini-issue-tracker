from tortoise import BaseDBAsyncClient


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS "users" (
            "id" UUID NOT NULL PRIMARY KEY,
            "email" VARCHAR(255) NOT NULL UNIQUE,
            "username" VARCHAR(50) NOT NULL UNIQUE,
            "password_hash" VARCHAR(128) NOT NULL,
            "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
            "updated_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS "idx_users_email_c7b9e7" ON "users" ("email");

        CREATE TABLE IF NOT EXISTS "projects" (
            "id" UUID NOT NULL PRIMARY KEY,
            "name" VARCHAR(120) NOT NULL,
            "description" TEXT NOT NULL DEFAULT '',
            "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
            "updated_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
            "owner_id" UUID NOT NULL REFERENCES "users" ("id") ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS "idx_projects_owner_6ebb3a" ON "projects" ("owner_id");

        CREATE TABLE IF NOT EXISTS "project_members" (
            "project_id" UUID NOT NULL REFERENCES "projects" ("id") ON DELETE CASCADE,
            "user_id" UUID NOT NULL REFERENCES "users" ("id") ON DELETE CASCADE,
            PRIMARY KEY ("project_id", "user_id")
        );
        CREATE INDEX IF NOT EXISTS "idx_project_members_project_ba9aa8" ON "project_members" ("project_id");
        CREATE INDEX IF NOT EXISTS "idx_project_members_user_6b03b0" ON "project_members" ("user_id");

        CREATE TABLE IF NOT EXISTS "issues" (
            "id" UUID NOT NULL PRIMARY KEY,
            "title" VARCHAR(200) NOT NULL,
            "description" TEXT NOT NULL DEFAULT '',
            "status" VARCHAR(20) NOT NULL DEFAULT 'TODO',
            "priority" VARCHAR(20) NOT NULL DEFAULT 'MEDIUM',
            "due_date" DATE,
            "archived" BOOL NOT NULL DEFAULT FALSE,
            "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
            "updated_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
            "assignee_id" UUID REFERENCES "users" ("id") ON DELETE SET NULL,
            "project_id" UUID NOT NULL REFERENCES "projects" ("id") ON DELETE CASCADE,
            "reporter_id" UUID NOT NULL REFERENCES "users" ("id") ON DELETE CASCADE,
            CONSTRAINT "chk_issues_status" CHECK ("status" IN ('TODO', 'IN_PROGRESS', 'DONE')),
            CONSTRAINT "chk_issues_priority" CHECK ("priority" IN ('LOW', 'MEDIUM', 'HIGH', 'CRITICAL'))
        );
        CREATE INDEX IF NOT EXISTS "idx_issues_project_archived_d7373d" ON "issues" ("project_id", "archived");
        CREATE INDEX IF NOT EXISTS "idx_issues_project_status_534adf" ON "issues" ("project_id", "status");
        CREATE INDEX IF NOT EXISTS "idx_issues_project_priority_2dd40e" ON "issues" ("project_id", "priority");
        CREATE INDEX IF NOT EXISTS "idx_issues_assignee_947ecc" ON "issues" ("assignee_id");
        CREATE INDEX IF NOT EXISTS "idx_issues_due_date_0b5c8d" ON "issues" ("due_date");

        CREATE TABLE IF NOT EXISTS "issue_activities" (
            "id" UUID NOT NULL PRIMARY KEY,
            "field" VARCHAR(50) NOT NULL,
            "old_value" TEXT,
            "new_value" TEXT,
            "created_at" TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
            "actor_id" UUID NOT NULL REFERENCES "users" ("id") ON DELETE CASCADE,
            "issue_id" UUID NOT NULL REFERENCES "issues" ("id") ON DELETE CASCADE
        );
        CREATE INDEX IF NOT EXISTS "idx_issue_activities_issue_created_2d5467" ON "issue_activities" ("issue_id", "created_at");
    """


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        DROP TABLE IF EXISTS "issue_activities";
        DROP TABLE IF EXISTS "issues";
        DROP TABLE IF EXISTS "project_members";
        DROP TABLE IF EXISTS "projects";
        DROP TABLE IF EXISTS "users";
    """
