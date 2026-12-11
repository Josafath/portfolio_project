"use client";

import Link from "next/link";

type Props = React.ComponentProps<typeof Link>;

/**
 * A <Link> for in-page anchors such as "/#contact".
 *
 * Next's router doesn't scroll when the current URL has a query string ("/?igsh=…", "/?fbclid=…" from
 * Instagram or WhatsApp): it changes the URL to "/#contact" and the page stays where it was. So when the
 * target is on the current page, scroll to it ourselves (the CSS handles smooth scrolling and the header
 * offset) and keep the query in the URL. Any other link falls through to <Link>.
 */
export function HashLink({ onClick, ...props }: Props & { ref?: React.Ref<HTMLAnchorElement> }) {
  return (
    <Link
      {...props}
      onClick={(e) => {
        onClick?.(e);
        if (e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;

        const href = typeof props.href === "string" ? props.href : (props.href.pathname ?? "") + (props.href.hash ?? "");
        const [path, hash] = href.split("#");
        if (!hash || (path || location.pathname) !== location.pathname) return;
        const target = document.getElementById(hash);
        if (!target) return;

        e.preventDefault();
        history.pushState(null, "", `${location.pathname}${location.search}#${hash}`);
        target.scrollIntoView();
      }}
    />
  );
}
