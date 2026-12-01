"""The dev Instagram account changed from @josafath.dev to @josafath_dev."""
from django.db import migrations


def rename(apps, schema_editor, old, new):
    SocialLink = apps.get_model("portfolio", "SocialLink")
    SocialLink.objects.filter(platform="instagram", handle=f"@{old}").update(
        handle=f"@{new}", url=f"https://www.instagram.com/{new}/"
    )


class Migration(migrations.Migration):
    dependencies = [
        ("portfolio", "0007_failed_login"),
    ]

    operations = [
        migrations.RunPython(
            lambda apps, editor: rename(apps, editor, "josafath.dev", "josafath_dev"),
            lambda apps, editor: rename(apps, editor, "josafath_dev", "josafath.dev"),
        ),
    ]
