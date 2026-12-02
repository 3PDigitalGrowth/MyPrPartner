import Link from "next/link";
import HeldLink from "@/components/shared/HeldLink";
import type { ArticleDoc } from "@/content/articles/types";

const linkClass = "text-teal underline underline-offset-4 hover:text-teal-dark";
const leadClass = "font-semibold text-text-dark";

/**
 * Lyall Mercer's crisis communication plan guide. Body is the version approved
 * in the content studio on 2 Dec 2026 (crisis-communication-plan-guide),
 * approved by Mark, and published by the auto-publisher. Only house-style
 * changes were applied ("program" spelling); the wording is otherwise as
 * approved.
 */
export const card = {
  slug: "crisis-communication-plan",
  title:
    "Crisis communication plan: What to include, a simple template and why a plan is only the beginning",
  summary:
    "What belongs in a crisis communication plan, a simple template to adapt and a worked example of the first hour. Lyall Mercer on why a plan only works when the people named in it have rehearsed their roles.",
  readTimeMinutes: 11,
  tags: ["crisis communication plan", "crisis communication", "crisis preparedness", "holding statements"],
  seoTitle: "Crisis Communication Plan: Template and Guide | My PR Partner",
  seoDescription:
    "What to include in a crisis communication plan, a simple template, a worked first-hour example and why Australian organisations must test their plan.",
  heroImageAlt:
    "A team at an office table overlooking Sydney Harbour reviews printed crisis communication plan documents in natural daylight",
  heroPrompt:
    "Editorial photograph of a small crisis communication planning session in a modern Australian office, a team around a table with printed plan documents, contact sheets and a laptop, hands and paperwork in focus, natural daylight through large windows, navy and teal palette, 16:9, no legible text, no logos, no face as the focus",
} as const;

export const doc: ArticleDoc = {
  slug: card.slug,
  lede: "A crisis communication plan sets out who decides, who speaks, who approves and how you reach each of your publics when something goes wrong. A good one is short. It names people and their deputies, sets the triggers that activate it, includes holding statements ready to adapt and lists every channel and contact you will need in the first hour. It only works, though, if the people named in it understand and know how to use it.",
  keywords: [
    "crisis communication plan",
    "crisis communication plan template",
    "crisis communication plan australia",
    "holding statement",
    "crisis team roles",
    "tabletop exercise",
    "crisis management plan",
    "notifiable data breach communication",
  ],
  sections: [
    {
      id: "introduction",
      title: "Introduction",
      blocks: [
        {
          t: "p",
          text: "While many organisations have some kind of crisis document, fewer have one that would help at 9pm on a Sunday, when the chief executive is overseas, a journalist wants comment within the hour, or staff are already reading about it online.",
        },
        {
          t: "p",
          text: "This guide explains what belongs in a crisis communication plan, gives you a simple template to adapt, walks through the first hour of a crisis using that template and covers the part most plans leave out: making sure people can actually use it under pressure.",
        },
      ],
    },
    {
      id: "key-takeaways",
      title: "Key takeaways",
      blocks: [
        {
          t: "p",
          text: "These are key points to keep in mind as you write or review your plan.",
        },
        {
          t: "ul",
          items: [
            "A crisis communication plan connects to your operational response. It cannot stand on its own.",
            "Name a deputy for every role. Crises rarely happen when everyone is available.",
            "Keep the approval chain short and make sure it still works after hours.",
            "Prioritise communication with your internal publics wherever possible. Staff and members should not first hear the news from social media.",
            "Prepare holding statements in advance, then adapt them to the facts.",
            "Test the plan with an exercise at least once a year, and update contacts far more often.",
          ],
        },
      ],
    },
    {
      id: "summary-table",
      title: "Summary table",
      blocks: [
        {
          t: "p",
          text: "Each part of the plan answers a question someone will ask in the first hour. If the plan cannot answer it, your team will be improvising.",
        },
        {
          t: "table",
          head: ["Section", "The question it answers", "Common gap"],
          rows: [
            ["Activation", "When do we switch the plan on?", "Triggers too vague, so nobody acts until it is obvious"],
            ["Crisis team", "Who is in the room?", "No deputies named"],
            ["Decision rights", "Who approves what we say?", "Approvals that stall outside business hours"],
            ["Publics", "Who needs to hear from us, and in what order?", "Media first, staff last"],
            ["Holding statements", "What do we say before we know everything?", "Written from scratch under pressure"],
            ["Channels and spokespeople", "How do we say it, and who says it?", "One spokesperson, no backup"],
            ["Monitoring", "What are people saying and is it accurate?", "Nobody assigned to watch"],
            ["Contacts", "How do we reach everyone?", "Out-of-date numbers"],
            ["Records and review", "What happened, and what do we change?", "No debrief, so the same mistakes repeat"],
          ],
        },
      ],
    },
    {
      id: "what-is-a-crisis-communication-plan",
      title: "What is a crisis communication plan?",
      blocks: [
        {
          t: "p",
          text: "A crisis communication plan is the part of your crisis preparation that guides how you communicate: what you say, to whom, when, through which channels and with whose approval.",
        },
        {
          t: "p",
          text: "It is not the same as a crisis management plan, although the two must link closely. A crisis management plan covers the operational response, such as keeping people safe, continuing services, securing systems and managing resources. The crisis communication plan explains the response to the people who need to know about it. When the two documents are written by different teams and never aligned, the gaps usually show up at the worst possible moment.",
        },
        { t: "cta", preset: "issue-or-crisis" },
      ],
    },
    {
      id: "what-goes-in-a-crisis-communication-plan",
      title: "What goes in a crisis communication plan?",
      blocks: [
        {
          t: "p",
          text: "Every crisis communication plan will look a little different, but the strongest ones share the same building blocks.",
        },
        { t: "h3", text: "Activation: what switches the plan on" },
        {
          t: "p",
          text: "Set clear triggers. They might include a threat to someone's safety, a serious service disruption, an allegation of misconduct, a cyber incident or data breach, regulatory attention or sustained public criticism. Say who can activate the plan and what happens if that person cannot be reached.",
        },
        {
          t: "p",
          text: (
            <>
              The triggers should also help people{" "}
              <Link href="/issue-or-crisis" className={linkClass}>
                separate an issue from a crisis
              </Link>
              . Not every angry comment is a crisis, and not every quiet problem is safe to ignore.
            </>
          ),
        },
        { t: "h3", text: "The crisis team: roles and deputies" },
        {
          t: "p",
          text: "List the roles, not just the names. A typical team includes someone to lead, someone responsible for the facts, a communications lead, a people and culture contact, a legal adviser and an operational lead. Give every role a deputy. People are on leave, unwell, travelling or directly involved in the problem itself.",
        },
        { t: "h3", text: "Decision rights and approvals" },
        {
          t: "p",
          text: "When preparing a crisis communication plan, it's important to confirm in advance who approves public statements, internal messages and responses to journalists. Keep the chain as short as you safely can. An approval process that needs four signatures is unlikely to work effectively at 11pm. Include what happens when the person who would normally approve is the subject of the allegation.",
        },
        { t: "h3", text: "List your publics in order" },
        {
          t: "p",
          text: "List every group that may need to hear from you, and the order you will reach them. Internal publics will often be among the first to be briefed, including staff, volunteers, members and the board. Other priority publics may include those directly affected, such as families, customers or clients, as well as regulators, partners, the community and the media.",
        },
        {
          t: "p",
          text: "The order can change with the crisis, but thinking it through in advance stops the common mistake of briefing journalists before your own people.",
        },
        { t: "h3", text: "Holding statements" },
        {
          t: "p",
          text: "A holding statement is a short first response that acknowledges what has happened, shows concern for the people affected, says what you are doing and tells people when they will hear more. Prepare a few templates for your most likely scenarios so nobody writes from a blank page under pressure. Then adapt them carefully. A template sent unchanged reads like one.",
        },
        { t: "h3", text: "Channels and spokespeople" },
        {
          t: "p",
          text: (
            <>
              Note which channels you will use for each public: email, text, intranet, your website,
              social media, direct calls or letters. Name a primary spokesperson and at least one
              backup, and make sure both have been{" "}
              <HeldLink href="/crisis-media-training" className={linkClass}>
                prepared for media questions
              </HeldLink>
              .
            </>
          ),
        },
        { t: "h3", text: "Monitoring and listening" },
        {
          t: "p",
          text: (
            <>
              Assign someone to watch news coverage,{" "}
              <Link href="/articles/social-media-crisis-management" className={linkClass}>
                social media
              </Link>{" "}
              and enquiries, and to report what people are saying and whether it is accurate. This
              feeds every decision that follows.
            </>
          ),
        },
        { t: "h3", text: "Contacts" },
        {
          t: "p",
          text: "Keep current contact details for the crisis team, key staff, board members, regulators, insurers, legal advisers and important partners. Store a copy somewhere that still works if your own systems are down.",
        },
        { t: "h3", text: "Records and review" },
        {
          t: "p",
          text: "Record decisions, approvals, timings and what was said to whom. Afterwards, hold a debrief and turn what you learned into specific changes to the plan.",
        },
      ],
    },
    {
      id: "a-simple-crisis-communication-plan-template",
      title: "A simple crisis communication plan template",
      blocks: [
        {
          t: "p",
          text: "Use this outline as a starting point and fill it in with your own people, publics and risks.",
        },
        {
          t: "ol",
          items: [
            {
              lead: "Purpose and scope.",
              text: "What the plan covers and how it links to your crisis management or business continuity plan.",
            },
            {
              lead: "Activation.",
              text: "Triggers, who can activate the plan and how the team is called together.",
            },
            {
              lead: "Crisis team.",
              text: "Each role, the person in it, their deputy and how to reach both at any hour.",
            },
            {
              lead: "Decision rights.",
              text: "Who approves internal messages, public statements and media responses, with after-hours arrangements.",
            },
            {
              lead: "Publics.",
              text: "Every group you may need to reach, in priority order, with the channel for each.",
            },
            {
              lead: "Holding statements.",
              text: "Three to five short templates for your most likely scenarios.",
            },
            {
              lead: "Spokespeople.",
              text: "The primary spokesperson, the backup and the topics each can speak on.",
            },
            {
              lead: "Monitoring.",
              text: "Who watches media and social channels, and how often they report.",
            },
            {
              lead: "Contact lists.",
              text: "Internal and external contacts, stored where you can reach them offline.",
            },
            {
              lead: "Records.",
              text: "A simple log of decisions, approvals and communications.",
            },
            {
              lead: "Recovery and review.",
              text: "How you will rebuild trust, debrief and update the plan.",
            },
          ],
        },
        { t: "cta", preset: "checklist" },
      ],
    },
    {
      id: "a-worked-example-the-first-hour",
      title: "A worked example: the first hour",
      blocks: [
        {
          t: "p",
          text: "Here is how the plan works in practice. This is an illustrative scenario, not a real case.",
        },
        {
          t: "p",
          text: "A not-for-profit learns late on a Friday afternoon that someone has gained unauthorised access to its supporter database. The technology provider confirms that names, email addresses and some donation histories may have been viewed. No bank details are held in that system.",
        },
        {
          t: "p",
          text: (
            <>
              <strong className={leadClass}>Activation.</strong> A data breach is one of the
              plan&apos;s triggers, so the operations manager calls the chief executive, who
              activates the plan. The crisis team is reached through the after-hours list.
            </>
          ),
        },
        {
          t: "p",
          text: (
            <>
              <strong className={leadClass}>Facts first.</strong> The team separates what is
              confirmed (unauthorised access occurred and certain information may have been viewed)
              from what is unknown (how many records were viewed and whether data has been shared).
              They agree not to speculate publicly about what remains unknown.
            </>
          ),
        },
        {
          t: "p",
          text: (
            <>
              <strong className={leadClass}>Obligations.</strong> Legal advice is sought straight
              away on whether the breach is likely to be notifiable under the Notifiable Data
              Breaches scheme, which can require notice to the Office of the Australian Information
              Commissioner and to affected individuals.
            </>
          ),
        },
        {
          t: "p",
          text: (
            <>
              <strong className={leadClass}>Internal publics.</strong> Staff and the board are told
              what has happened before anything is said publicly, along with where questions should
              go and a reminder that every internal message may become public.
            </>
          ),
        },
        {
          t: "p",
          text: (
            <>
              <strong className={leadClass}>Holding statement.</strong> The team adapts its prepared
              data breach template:
            </>
          ),
        },
        {
          t: "quote",
          text: "We have learned that an unauthorised party accessed part of our supporter database. We are working with specialists to understand exactly what was viewed and we have taken steps to secure our systems. No bank or card details are stored in this system. We know our supporters trust us with their information and we take that seriously. We will contact affected individuals directly and share an update by [time].",
        },
        {
          t: "p",
          text: (
            <>
              <strong className={leadClass}>Media and monitoring.</strong> The communications lead
              handles enquiries using the statement, and one person monitors social media and the
              inbox for questions and misinformation.
            </>
          ),
        },
        {
          t: "p",
          text: (
            <>
              <strong className={leadClass}>Records.</strong> Every decision and approval is logged
              with a time.
            </>
          ),
        },
        {
          t: "p",
          text: "None of this is complicated. What makes the difference is that the roles, triggers, template and contacts were decided before Friday afternoon.",
        },
      ],
    },
    {
      id: "why-a-plan-alone-isnt-enough",
      title: "Why a plan alone isn't enough",
      blocks: [
        {
          t: "p",
          text: "A plan has little value if the people named in it have never rehearsed their roles. On paper, everything works. In practice, contact details are out of date, the approval process collapses outside business hours and people who have never practised hesitate at exactly the moment they need to act.",
        },
        {
          t: "p",
          text: (
            <>
              A plan records intended actions.{" "}
              <Link href="/articles/crisis-management-training" className={linkClass}>
                Training
              </Link>{" "}
              builds the judgement to apply them. An exercise tests whether the whole system holds
              up. You need all three.
            </>
          ),
        },
        {
          t: "p",
          text: "A tabletop exercise is the simplest test. Gather the crisis team, introduce a realistic scenario in stages, give them new information as it develops and ask them to make decisions and draft communications against the clock. Then debrief. You will find gaps you would never see by reading the document.",
        },
        { t: "cta", preset: "masterclass" },
      ],
    },
    {
      id: "how-often-should-you-test-and-update-the-plan",
      title: "How often should you test and update the plan?",
      blocks: [
        {
          t: "p",
          text: "We suggest checking contact details at least every quarter, reviewing the whole plan once a year and running an exercise at least once a year. Update the plan whenever something significant changes: new leadership, a restructure, a new service, a new system or a near miss. After any real incident, debrief within a few weeks while memories are fresh.",
        },
      ],
    },
    {
      id: "are-free-crisis-communication-plan-templates-worth-using",
      title: "Are free crisis communication plan templates worth using?",
      blocks: [
        {
          t: "p",
          text: "Free templates are a reasonable starting point. They show the headings you need and save you from forgetting a section.",
        },
        {
          t: "p",
          text: "Their limit is that they cannot know your organisation. A template does not know who your publics are, which risks you face, who has authority to approve a statement or how your team behaves under pressure. Use one to get started, then fill it with your own decisions and test it.",
        },
      ],
    },
    {
      id: "build-the-skills-behind-the-plan",
      title: "Build the skills behind the plan",
      blocks: [
        {
          t: "p",
          text: (
            <>
              A plan is the start of crisis readiness, not the end of it. The{" "}
              <Link href="/crisis-masterclass" className={linkClass}>
                My PR Partner Crisis Masterclass
              </Link>{" "}
              is a 12-month online program that builds the judgement behind the document: telling
              issues from crises, leading through emotion and escalation, owning your narrative and
              owning accountability without fuelling liability. It includes the Crisis Ready® course
              presented by Melissa Agnes, practical resources from Lyall Mercer and a monthly
              Q&amp;A where you can bring your own plan and questions.
            </>
          ),
        },
      ],
    },
  ],
  faq: [
    {
      question:
        "What is the difference between a crisis management plan and a crisis communication plan?",
      answer:
        "The crisis management plan covers the operational response: safety, continuity, systems and resources. The crisis communication plan covers how you explain that response to your publics. They should link closely, and ideally be tested together.",
    },
    {
      question: "What are the phases of a crisis?",
      answer:
        "Frameworks differ. The Crisis and Emergency Risk Communication (CERC) approach from the United States Centers for Disease Control and Prevention uses five phases: pre-crisis, initial, maintenance, resolution and evaluation. Many organisations simply plan for before, during and after.",
    },
    {
      question: "What types of crisis should a plan cover?",
      answer:
        "Start with the risks most likely for your organisation. Common categories include safety incidents, cyber attacks and data breaches, allegations of misconduct, product or service failures, severe weather and natural disasters, financial or legal problems, and online attacks or misinformation.",
    },
    {
      question: "Who should write the crisis communication plan?",
      answer:
        "Communications usually leads, but the plan needs input from leadership, operations, people and culture, legal and technology. The people who will use it should help shape it, because they know where the real bottlenecks are.",
    },
    {
      question: "How long should a crisis communication plan be?",
      answer:
        "As short as it can be while still answering the questions in the first hour. Many organisations keep a few pages of core plan and put contact lists and templates in appendices that are easy to find quickly.",
    },
  ],
  references: [
    {
      name: "Office of the Australian Information Commissioner, Data breach preparation and response",
      href: "https://www.oaic.gov.au/privacy/notifiable-data-breaches/data-breach-preparation-and-response",
    },
    {
      name: "Centers for Disease Control and Prevention, Crisis and Emergency Risk Communication (CERC) manual",
      href: "https://emergency.cdc.gov/cerc/manual/index.asp",
    },
    {
      name: "Australian Institute for Disaster Resilience, Managing organisational crises masterclass",
      href: "https://knowledge.aidr.org.au/resources/managing-organisational-crises-masterclass/",
    },
    {
      name: "My PR Partner, Unlocking the Power of Crisis Management Training",
      href: "https://myprpartner.com/articles/crisis-management-training",
    },
  ],
  related: [
    "crisis-management-training",
    "issue-or-crisis-why-the-label-decides-the-response",
    "social-media-crisis-management",
  ],
};
