import re
from urllib.parse import urlencode

from django.conf import settings
from django.contrib import admin
from django.utils.html import format_html

from .admin_login import ThrottledAdminAuthenticationForm
from .models import (
    ContactMessage,
    Experience,
    Improvement,
    Milestone,
    Project,
    ProjectVersion,
    Service,
    SocialLink,
    Technology,
)

SITE_URL = "https://josafath-dev.vercel.app"
SIGNATURE = "Saludos,\nJosafath Cerón\njosafath-dev.vercel.app"

# What each service needs to be quoted, keyed by its English title (the Spanish one reads better in the email)
SERVICE_QUESTIONS = {
    "Websites and landing pages": [
        "¿Qué quieres que haga la gente al entrar: comprarte, escribirte, agendar una cita?",
        "¿Ya tienes dominio, logo y textos, o hay que crearlos?",
        "¿Hay algún sitio que te guste como referencia?",
    ],
    "Full web apps": [
        "¿Quién la va a usar y qué es lo principal que tiene que poder hacer?",
        "¿Necesita inicio de sesión, pagos o un panel de administración?",
        "¿Ya hay algo hecho (diseño, un sistema actual, un Excel) o empezamos de cero?",
    ],
    "APIs and backends": [
        "¿Qué app o sistema va a consumir la API?",
        "¿Hay que conectarla con algo que ya existe (base de datos, pagos, otro servicio)?",
        "¿Ya tienen servidor o hosting, o lo elegimos juntos?",
    ],
    "Desktop apps": [
        "¿En qué sistema se va a usar: Windows, Mac o Linux?",
        "¿Cuántas personas la usarían y necesita funcionar sin internet?",
        "¿Hoy cómo lo resuelven: Excel, papel u otro programa?",
    ],
}
UNKNOWN_SERVICE_QUESTIONS = [
    "¿Qué problema quieres resolver y quién lo va a usar?",
    "¿Lo imaginas como página web, sistema en línea o app de escritorio? Si no sabes, lo vemos juntos.",
    "¿Ya hay algo hecho o empezamos de cero?",
]


def reply_email(message):
    """Subject and body for the first reply: thanks, a few questions to scope the work, and the original message quoted."""
    first_name = message.name.split()[0] if message.name.strip() else ""
    if message.kind == ContactMessage.Kind.JOB:
        subject = "Re: oferta de trabajo"
        intro = ("Gracias por escribirme y por revisar mi portafolio. Me interesa conocer más de la vacante. "
                 "Para ver si encajo, ¿me compartes estos datos?")
        questions = [
            "¿Qué empresa es y cuál es el puesto? Si tienes la descripción, me ayuda mucho.",
            "¿Es remoto, híbrido o presencial? Si no es remoto, ¿en qué ciudad?",
            "¿Con qué stack trabaja el equipo?",
            "¿Cuál es el rango salarial y el tipo de contratación?",
            "¿Cómo es el proceso (entrevistas, prueba técnica) y en qué tiempos?",
        ]
        closing = f"Te dejo mi CV por si lo necesitas: {SITE_URL}/cv/josafath-ceron-cv-es.pdf\n\nQuedo atento."
    else:
        if message.service:
            subject = f"Re: {message.service.title_es}"
            about = f"sobre «{message.service.title_es}»"
        else:
            subject = "Re: tu mensaje en mi portafolio"
            about = "sobre tu proyecto"
        intro = f"Gracias por escribirme {about}. Para darte una propuesta clara, cuéntame un poco más:"
        specific = SERVICE_QUESTIONS.get(message.service.title_en, UNKNOWN_SERVICE_QUESTIONS) if message.service else UNKNOWN_SERVICE_QUESTIONS
        questions = [
            *specific,
            "¿Para cuándo lo necesitas?",
            "¿Con qué presupuesto cuentas? Con un rango me basta para proponerte algo realista.",
        ]
        closing = ("Con eso te preparo una propuesta con alcance, tiempos y costo. "
                   "Si lo prefieres, también podemos agendar una llamada de 15 minutos.")
    numbered = "\n".join(f"{n}. {question}" for n, question in enumerate(questions, start=1))
    quoted = "\n".join(f"> {line}" for line in message.message.splitlines())
    body = f"Hola {first_name},\n\n{intro}\n\n{numbered}\n\n{closing}\n\n{SIGNATURE}\n\n{quoted}"
    return subject, body


def whatsapp_greeting(message):
    """A shorter first message for WhatsApp: who's writing, why, and the questions that matter most."""
    first_name = message.name.split()[0] if message.name.strip() else ""
    if message.kind == ContactMessage.Kind.JOB:
        intro = "Vi tu mensaje en mi portafolio sobre una vacante y me interesa saber más. ¿Me cuentas?"
        questions = [
            "¿Qué empresa es y cuál es el puesto?",
            "¿Es remoto, híbrido o presencial?",
            "¿Cuál es el rango salarial?",
            "¿Cómo sigue el proceso?",
        ]
        closing = f"Mi CV está aquí: {SITE_URL}/cv/josafath-ceron-cv-es.pdf"
    else:
        about = f"sobre «{message.service.title_es}»" if message.service else "sobre tu proyecto"
        intro = f"Vi tu mensaje en mi portafolio {about}. Para darte una propuesta clara, cuéntame:"
        specific = SERVICE_QUESTIONS.get(message.service.title_en, UNKNOWN_SERVICE_QUESTIONS) if message.service else UNKNOWN_SERVICE_QUESTIONS
        questions = [*specific[:2], "¿Para cuándo lo necesitas?", "¿Con qué presupuesto cuentas? Con un rango me basta."]
        closing = "Con eso te armo una propuesta. Si prefieres, hacemos una llamada corta."
    numbered = [f"{n}. {question}" for n, question in enumerate(questions, start=1)]
    return "\n".join([f"¡Hola {first_name}! Soy Josafath Cerón 👋", "", intro, *numbered, "", closing])


admin.site.site_header = "Portafolio · admin"
admin.site.site_title = "Portafolio"
admin.site.login_form = ThrottledAdminAuthenticationForm


class ProjectVersionInline(admin.TabularInline):
    model = ProjectVersion
    extra = 0


class ImprovementInline(admin.StackedInline):
    model = Improvement
    extra = 0
    fields = (("aspect_es", "aspect_en"), ("before_es", "before_en"), ("after_es", "after_en"), "order")


@admin.register(Technology)
class TechnologyAdmin(admin.ModelAdmin):
    list_display = ("name", "category")
    list_editable = ("category",)
    list_filter = ("category",)
    search_fields = ("name",)


@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ("name", "started_year", "order", "is_published")
    list_editable = ("order", "is_published")
    prepopulated_fields = {"slug": ("name",)}
    filter_horizontal = ("technologies",)
    inlines = (ProjectVersionInline, ImprovementInline)


@admin.register(Milestone)
class MilestoneAdmin(admin.ModelAdmin):
    list_display = ("shape", "title_es", "year", "order", "is_published")
    list_editable = ("order", "is_published")
    filter_horizontal = ("technologies",)


@admin.register(Experience)
class ExperienceAdmin(admin.ModelAdmin):
    list_display = ("role_es", "company_es", "start", "end", "order", "is_published")
    list_editable = ("order", "is_published")
    filter_horizontal = ("technologies",)
    fields = (
        ("company_es", "company_en"), ("role_es", "role_en"), ("start", "end"),
        ("highlights_es", "highlights_en"), "technologies", ("order", "is_published"),
    )


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):
    list_display = ("title_es", "order")
    list_editable = ("order",)
    filter_horizontal = ("examples",)


@admin.register(SocialLink)
class SocialLinkAdmin(admin.ModelAdmin):
    list_display = ("platform", "handle", "category", "order", "is_published")
    list_editable = ("order", "is_published")
    list_filter = ("category",)


@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("name", "email", "kind", "service", "created_at", "is_read", "whatsapp", "reply")
    list_filter = ("is_read", "kind", "service")
    search_fields = ("name", "email", "message")
    readonly_fields = ("whatsapp", "reply", "kind", "name", "email", "phone", "service", "message", "created_at")
    actions = ("mark_as_read",)

    def has_add_permission(self, request):
        return False

    @admin.display(description="WhatsApp")
    def whatsapp(self, obj):
        digits = re.sub(r"\D", "", obj.phone)
        if not digits:
            return "—"
        # A 10-digit number is Mexican: WhatsApp needs the country code
        if len(digits) == 10:
            digits = f"52{digits}"
        url = f"https://wa.me/{digits}?{urlencode({'text': whatsapp_greeting(obj)})}"
        return format_html('<a class="button" href="{}" target="_blank" rel="noopener">WhatsApp ↗</a>', url)

    @admin.display(description="Responder")
    def reply(self, obj):
        subject, body = reply_email(obj)
        # Gmail's compose window in the configured account; any mail app otherwise
        if settings.CONTACT_REPLY_GMAIL:
            query = {"view": "cm", "fs": "1", "authuser": settings.CONTACT_REPLY_GMAIL, "to": obj.email, "su": subject, "body": body}
            url = f"https://mail.google.com/mail/?{urlencode(query)}"
        else:
            url = f"mailto:{obj.email}?{urlencode({'subject': subject, 'body': body})}"
        return format_html('<a class="button" href="{}" target="_blank" rel="noopener">Responder ↗</a>', url)

    @admin.action(description="Marcar como leídos")
    def mark_as_read(self, request, queryset):
        queryset.update(is_read=True)
