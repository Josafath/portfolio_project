import { notFound } from "next/navigation";
import { Contact } from "@/components/sections/Contact";
import { Experience } from "@/components/sections/Experience";
import { Hero } from "@/components/sections/Hero";
import { ProjectsGallery } from "@/components/sections/ProjectsGallery";
import { Services } from "@/components/sections/Services";
import { Story } from "@/components/sections/Story";
import { hasLocale } from "@/i18n/config";
import { getDictionary } from "@/i18n/dictionaries";
import { getExperience, getMilestones, getProjects, getServices, getSocialLinks, getTechnologies } from "@/lib/api";
import { localePath, SITE_URL } from "@/lib/site";

export default async function Home({ params }: PageProps<"/[lang]">) {
  const { lang } = await params;
  if (!hasLocale(lang)) notFound();
  const dict = getDictionary(lang);
  const [projects, milestones, jobs, technologies, services, socials] = await Promise.all([
    getProjects(lang),
    getMilestones(lang),
    getExperience(lang),
    getTechnologies(),
    getServices(lang),
    getSocialLinks(),
  ]);

  // Tells Google the site's name (otherwise results show "Vercel") and who it belongs to
  const structuredData = [
    { "@context": "https://schema.org", "@type": "WebSite", name: "josafath.dev", alternateName: "Josafath Cerón", url: `${SITE_URL}/` },
    {
      "@context": "https://schema.org",
      "@type": "Person",
      name: "Josafath Cerón",
      jobTitle: dict.meta.title.split(" · ")[1],
      description: dict.meta.description,
      knowsAbout: dict.meta.topics,
      url: `${SITE_URL}${localePath(lang)}`,
      sameAs: socials.map((social) => social.url),
    },
  ];

  return (
    <main>
      <script type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(structuredData).replace(/</g, "\\u003c") }} />
      <Hero lang={lang} dict={dict} />
      <Story milestones={milestones} dict={dict} />
      <Experience jobs={jobs} technologies={technologies} projects={projects} lang={lang} dict={dict} />
      <ProjectsGallery projects={projects} lang={lang} dict={dict} />
      <Services services={services} projects={projects} lang={lang} dict={dict} />
      <Contact services={services} socials={socials} lang={lang} dict={dict} />
    </main>
  );
}
