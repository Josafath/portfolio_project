"""
What the work has added up to since the CV: the company job gets its newer
highlights, and the freelance projects get their own entry. No client names.
"""
import datetime

from django.db import migrations

COMPANY = "Universo de Fragancias"

JOB_BEFORE = (
    "Desarrollé módulos con la API REST de Tiendanube que generan reportes de ventas diarios, semanales y "
    "mensuales y automatizan cancelaciones de pedidos, ahorrando tiempo a las áreas de inventario, "
    "retenciones y pedidos.\n"
    "Rediseñé la arquitectura de los módulos con peticiones asíncronas: la carga de datos bajó de 23 s "
    "a 3–4 s (~85% más rápido).\n"
    "Desarrollo y mantengo aplicaciones web y doy soporte técnico a la plataforma de e-commerce.\n"
    "Administro sitios y bases de datos MySQL con Plesk, trabajando con Git y Linux.",
    "Built modules on the Tiendanube REST API that generate daily, weekly and monthly sales reports and "
    "automate order cancellations, saving time for the inventory, tax withholding and order teams.\n"
    "Redesigned the module architecture with asynchronous requests, cutting data load time from 23 s "
    "to 3–4 s (~85% faster).\n"
    "Develop and maintain web applications and provide technical support for the e-commerce platform.\n"
    "Manage websites and MySQL databases through Plesk, working with Git and Linux.",
)

JOB_AFTER = (
    "Desarrollé módulos con la API REST de Tiendanube para dos tiendas en línea: reporte de pedidos y ventas, "
    "stock retenido por pedidos y cancelación masiva desde Excel con reposición de inventario y bitácora.\n"
    "Rediseñé la arquitectura de los módulos con peticiones asíncronas: la carga de datos bajó de 23 s "
    "a 3–4 s (~85% más rápido).\n"
    "Conecté el reporte de ventas con PayPal y Mercado Pago para mostrar el monto real de los reembolsos "
    "parciales, que Tiendanube no da.\n"
    "Migré la intranet a PHP 8: corregí errores en más de 35 clases y pasé los reportes de PHPExcel a "
    "PhpSpreadsheet.\n"
    "Cerré huecos de seguridad en el catálogo de productos (inyección SQL, ejecución de comandos y subida de "
    "archivos) y agregué permisos por acción.\n"
    "Aceleré el catálogo de ~7,900 productos: el filtro por imagen bajó de ~4.5 s a ~1.4 s.\n"
    "Escribo manuales de usuario para que cada área use los módulos sin depender de mí, y administro sitios "
    "y bases de datos MySQL con Plesk, Git y Linux.",
    "Built modules on the Tiendanube REST API for two online stores: an orders and sales report, stock held "
    "by open orders, and bulk order cancellation from Excel with stock restocking and an audit log.\n"
    "Redesigned the module architecture with asynchronous requests, cutting data load time from 23 s "
    "to 3–4 s (~85% faster).\n"
    "Connected the sales report to PayPal and Mercado Pago to show the real amount of partial refunds, "
    "which Tiendanube does not provide.\n"
    "Migrated the intranet to PHP 8: fixed errors in more than 35 classes and moved the reports from "
    "PHPExcel to PhpSpreadsheet.\n"
    "Closed security holes in the product catalog (SQL injection, command execution and file uploads) "
    "and added per-action permissions.\n"
    "Sped up the ~7,900-product catalog: the image filter went from ~4.5 s to ~1.4 s.\n"
    "Write user manuals so each team can use the modules without depending on me, and manage websites "
    "and MySQL databases with Plesk, Git and Linux.",
)

FREELANCE = {
    "company": ("Proyectos freelance", "Freelance projects"),
    "role": ("Desarrollador web", "Web developer"),
    "start": datetime.date(2026, 11, 1),
    "highlights": (
        "Construyo sitios para personas y pequeños negocios con Django REST Framework y Next.js, publicados en "
        "Vercel con PostgreSQL.\n"
        "Portafolios para una modelo y un bailarín, con un panel para que editen su contenido, estadísticas de "
        "visitas y fotos enlazadas desde Instagram.\n"
        "Invitación web para un baby shower: confirmación de asistencia por enlace personal, muro de mensajes, "
        "un juego con tabla de puntajes y un panel para la anfitriona.\n"
        "Rediseño del sitio web de un consultorio médico.\n"
        "Casi cada proyecto me pidió aprender algo nuevo: animaciones con GSAP, límites contra spam y paneles "
        "pensados para personas que no programan.",
        "Build sites for people and small businesses with Django REST Framework and Next.js, deployed on "
        "Vercel with PostgreSQL.\n"
        "Portfolios for a model and a dancer, with a panel to edit their own content, visit stats and photos "
        "linked from Instagram.\n"
        "A web invitation for a baby shower: RSVP through a personal link, a message wall, a game with a "
        "leaderboard and a panel for the host.\n"
        "Redesign of a medical practice's website.\n"
        "Almost every project asked me to learn something new: GSAP animations, spam limits and admin panels "
        "for people who don't code.",
    ),
    "technologies": ["Python", "Django", "Django REST Framework", "Next.js", "TypeScript", "PostgreSQL", "Vercel"],
}


def forward(apps, schema_editor):
    Experience = apps.get_model("portfolio", "Experience")
    Technology = apps.get_model("portfolio", "Technology")
    # Only the text that came from the CV is replaced; an entry edited in the admin is left alone
    Experience.objects.filter(company_es=COMPANY, highlights_es=JOB_BEFORE[0]).update(
        highlights_es=JOB_AFTER[0], highlights_en=JOB_AFTER[1]
    )
    job = Experience.objects.create(
        company_es=FREELANCE["company"][0], company_en=FREELANCE["company"][1],
        role_es=FREELANCE["role"][0], role_en=FREELANCE["role"][1],
        start=FREELANCE["start"], order=1,
        highlights_es=FREELANCE["highlights"][0], highlights_en=FREELANCE["highlights"][1],
    )
    job.technologies.set(Technology.objects.filter(name__in=FREELANCE["technologies"]))


def backward(apps, schema_editor):
    Experience = apps.get_model("portfolio", "Experience")
    Experience.objects.filter(company_es=FREELANCE["company"][0]).delete()
    Experience.objects.filter(company_es=COMPANY, highlights_es=JOB_AFTER[0]).update(
        highlights_es=JOB_BEFORE[0], highlights_en=JOB_BEFORE[1]
    )


class Migration(migrations.Migration):
    dependencies = [
        ("portfolio", "0009_contact_phone"),
    ]

    operations = [
        migrations.RunPython(forward, backward),
    ]
