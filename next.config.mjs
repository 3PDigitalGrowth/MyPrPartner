/** @type {import('next').NextConfig} */
const nextConfig = {
  experimental: {
    // The /admin routes are the site's only serverless functions. Without
    // these excludes Vercel's file tracer drags the whole workspace (265 MB
    // crisis_mc_content_library, 185 MB public/) into each function bundle
    // and blows the 250 MB uncompressed limit. public/ is served from the
    // CDN, never read by function code.
    outputFileTracingExcludes: {
      "*": [
        "./crisis_mc_content_library/**",
        "./public/**",
        "./docs/**",
        "./email-previews/**",
        "./scripts/**",
      ],
    },
  },
  images: {
    remotePatterns: [
      // Contentful media CDN - for article hero images and author avatars
      // once the /articles page is wired to Contentful. See
      // content/articles/CONTENTFUL_SETUP.md for the full setup.
      {
        protocol: "https",
        hostname: "images.ctfassets.net",
      },
      {
        protocol: "https",
        hostname: "downloads.ctfassets.net",
      },
    ],
  },
  async redirects() {
    return [
      // NOTE: host canonicalisation (www vs apex) is handled at the Vercel domain
      // level, not here. Adding a www->apex redirect in code while Vercel also
      // redirects apex->www causes an infinite ERR_TOO_MANY_REDIRECTS loop.
      // To make the apex canonical, set myprpartner.com as the primary domain in
      // Vercel (Project > Settings > Domains) so the platform does www->apex.
      // Charity & NFP program hidden - fold any traffic into the Business program.
      // Temporary (may return), so kept as a 302 and removed from the sitemap.
      {
        source: "/programs/charity",
        destination: "/programs/business",
        permanent: false,
      },

      // /crisis-masterclass/alt was the review draft Lyall approved on 11 Nov
      // 2026; it became the live /crisis-masterclass page on 14 Nov 2026.
      {
        source: "/crisis-masterclass/alt",
        destination: "/crisis-masterclass",
        permanent: true,
      },

      // crisismasterclass.com.au (and www) are attached to this Vercel project.
      // Every path on them lands on the masterclass sales page rather than the
      // homepage, tagged so GA4 reports the visit as a referral from that
      // domain. myprpartner.com.au redirects at the Vercel domain level.
      //
      // Links that already carry a utm_source (the EDMs link the short domain,
      // as Lyall asked) keep their own tags: the query passes through untouched
      // instead of being overwritten with the referral tags below.
      //
      // crisismasterclass.com.au/enrol is the link in the December EDM (EDM2,
      // the lesson email). It opens the short ads page, which holds visitors
      // about ten times longer than the full course page. Kept temporary so
      // the target can move without browsers caching the old one.
      {
        source: "/enrol",
        has: [{ type: "host", value: "(www\\.)?crisismasterclass\\.com\\.au" }],
        destination: "https://myprpartner.com/lp/crisis-masterclass",
        permanent: false,
      },
      {
        source: "/:path*",
        has: [
          { type: "host", value: "(www\\.)?crisismasterclass\\.com\\.au" },
          { type: "query", key: "utm_source" },
        ],
        destination: "https://myprpartner.com/crisis-masterclass",
        permanent: true,
      },
      {
        source: "/:path*",
        has: [{ type: "host", value: "(www\\.)?crisismasterclass\\.com\\.au" }],
        destination:
          "https://myprpartner.com/crisis-masterclass?utm_source=crisismasterclass.com.au&utm_medium=referral",
        permanent: true,
      },

      // ---------------------------------------------------------------------
      // Legacy WordPress URL map (added 2 Sep 2026).
      //
      // Google still ranks the pre-rebuild WordPress URLs and people still land
      // on them. Over 2 Jun - 30 Aug 2026 these paths took 281 Australian
      // impressions in Search Console and 292 page views in GA4, and every one
      // of them 404'd. Several still rank at positions 1-3 for their old
      // queries, so the link equity they carry is worth recovering.
      //
      // All permanent (308) - these moves are final, and a 308 tells Google to
      // transfer ranking signals to the new URL. Next normalises the trailing
      // slash first, so "/schools/" resolves via "/schools" and needs no
      // separate entry.
      // ---------------------------------------------------------------------

      // Program pages moved under /programs/
      { source: "/schools", destination: "/programs/schools", permanent: true },
      { source: "/business", destination: "/programs/business", permanent: true },
      {
        source: "/industry-associations",
        destination: "/programs/industry-associations",
        permanent: true,
      },
      {
        source: "/train-level-associations",
        destination: "/programs/industry-associations",
        permanent: true,
      },

      // About section moved under /about/
      { source: "/expert-trainers", destination: "/about/expert-trainers", permanent: true },
      { source: "/giving-back", destination: "/about/giving-back", permanent: true },

      // Old WooCommerce product URL for the masterclass.
      {
        source: "/product/crisis-masterclass",
        destination: "/crisis-masterclass",
        permanent: true,
      },

      // Pricing, plan-comparison and resource pages the rebuild folded into
      // the single /programs overview.
      { source: "/plan-pricing", destination: "/programs", permanent: true },
      { source: "/pr-support-options", destination: "/programs", permanent: true },
      { source: "/training-resources", destination: "/programs", permanent: true },
      { source: "/train-level", destination: "/programs", permanent: true },

      // Standalone video page had no equivalent in the rebuild.
      { source: "/video", destination: "/", permanent: true },

      // Articles whose content-studio slug differs from the page slug. Social
      // posts and review emails written from the studio linked the studio slug
      // (3 Dec 2026: all three 404'd).
      {
        source: "/articles/social-media-crisis-management-australia",
        destination: "/articles/social-media-crisis-management",
        permanent: true,
      },
      {
        source: "/articles/how-to-choose-a-crisis-communication-course",
        destination: "/articles/crisis-communication-course",
        permanent: true,
      },
      {
        source: "/articles/crisis-communication-plan-guide",
        destination: "/articles/crisis-communication-plan",
        permanent: true,
      },

      // Member area lives on Kajabi, not here. /members/* was the old
      // logged-in course area (53 GA4 views on the crisis masterclass path
      // alone), so send those people to the course login rather than the
      // marketing page - they already bought it.
      {
        source: "/login",
        destination: "https://courses.myprpartner.com/login",
        permanent: true,
      },
      {
        source: "/members/:path*",
        destination: "https://courses.myprpartner.com/login",
        permanent: true,
      },
    ];
  },
  async headers() {
    return [
      // Email preview pages are deployed for internal review only. Keep them out
      // of every search index (covers crawlers that ignore the meta robots tag).
      {
        source: "/preview-output/:path*",
        headers: [
          { key: "X-Robots-Tag", value: "noindex, nofollow" },
        ],
      },
    ];
  },
};

export default nextConfig;
