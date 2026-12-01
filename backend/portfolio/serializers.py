import re

from django.utils.translation import get_language
from rest_framework import serializers

from .models import ContactMessage, Experience, Improvement, Milestone, Project, ProjectVersion, Service, SocialLink, Technology

LANGUAGES = ("es", "en")
DEFAULT_LANGUAGE = "es"


class TranslatedField(serializers.ReadOnlyField):
    """Outputs `<field>_<lang>` under the plain field name, e.g. `title_en` as `title`."""

    def __init__(self, **kwargs):
        super().__init__(source="*", **kwargs)

    def to_representation(self, instance):
        lang = self.context.get("lang", DEFAULT_LANGUAGE)
        return getattr(instance, f"{self.field_name}_{lang}")


class ProjectVersionSerializer(serializers.ModelSerializer):
    summary = TranslatedField()

    class Meta:
        model = ProjectVersion
        fields = ("label", "year", "summary")


class ImprovementSerializer(serializers.ModelSerializer):
    aspect = TranslatedField()
    before = TranslatedField()
    after = TranslatedField()

    class Meta:
        model = Improvement
        fields = ("aspect", "before", "after")


class ProjectSerializer(serializers.ModelSerializer):
    tagline = TranslatedField()
    description = TranslatedField()
    technologies = serializers.SlugRelatedField(many=True, read_only=True, slug_field="name")
    versions = ProjectVersionSerializer(many=True, read_only=True)
    improvements = ImprovementSerializer(many=True, read_only=True)

    class Meta:
        model = Project
        fields = (
            "slug", "name", "tagline", "description", "repo_url", "live_url",
            "started_year", "technologies", "versions", "improvements",
        )


class MilestoneSerializer(serializers.ModelSerializer):
    title = TranslatedField()
    body = TranslatedField()
    technologies = serializers.SlugRelatedField(many=True, read_only=True, slug_field="name")

    class Meta:
        model = Milestone
        fields = ("year", "date", "shape", "title", "body", "repo", "commit_hash", "commit_message", "technologies")


class ExperienceSerializer(serializers.ModelSerializer):
    company = TranslatedField()
    role = TranslatedField()
    highlights = serializers.SerializerMethodField()
    technologies = serializers.SlugRelatedField(many=True, read_only=True, slug_field="name")

    class Meta:
        model = Experience
        fields = ("company", "role", "start", "end", "highlights", "technologies")

    def get_highlights(self, experience):
        lang = self.context.get("lang", DEFAULT_LANGUAGE)
        text = getattr(experience, f"highlights_{lang}")
        return [line.strip() for line in text.splitlines() if line.strip()]


class TechnologySerializer(serializers.ModelSerializer):
    """A technology of the stack, with the published projects that use it."""

    projects = serializers.SlugRelatedField(many=True, read_only=True, slug_field="slug")

    class Meta:
        model = Technology
        fields = ("name", "category", "projects")


class ServiceSerializer(serializers.ModelSerializer):
    title = TranslatedField()
    description = TranslatedField()
    examples = serializers.SlugRelatedField(many=True, read_only=True, slug_field="slug")

    class Meta:
        model = Service
        fields = ("id", "title", "description", "examples")


class SocialLinkSerializer(serializers.ModelSerializer):
    class Meta:
        model = SocialLink
        fields = ("platform", "handle", "url", "category")


def say(es: str, en: str) -> str:
    """Our own validation messages, in the request's Accept-Language like Django's built-in ones."""
    return en if (get_language() or "").startswith("en") else es


class ContactMessageSerializer(serializers.ModelSerializer):
    # Honeypot: hidden in the form, so only bots fill it in
    website = serializers.CharField(write_only=True, required=False, allow_blank=True)

    class Meta:
        model = ContactMessage
        fields = ("kind", "name", "email", "phone", "service", "message", "website")
        extra_kwargs = {"service": {"required": False, "allow_null": True}, "phone": {"required": False}}

    def validate_phone(self, phone):
        # Optional, but if it's there it has to be something WhatsApp can open
        if phone.strip() and not 10 <= len(re.sub(r"\D", "", phone)) <= 15:
            raise serializers.ValidationError(say("Escribe tu número a 10 dígitos, o con lada si es de otro país.", "Enter a 10-digit number, or include the country code."))
        return phone.strip()

    def validate(self, data):
        # A job offer isn't about one of the services
        if data.get("kind") == ContactMessage.Kind.JOB:
            data["service"] = None
        return data
