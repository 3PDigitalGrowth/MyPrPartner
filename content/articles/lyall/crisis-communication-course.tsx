import Link from "next/link";
import HeldLink from "@/components/shared/HeldLink";
import type { ArticleDoc } from "@/content/articles/types";

const linkClass = "text-teal underline underline-offset-4 hover:text-teal-dark";

/**
 * Lyall Mercer's guide to choosing a crisis communication course. Body is the
 * version approved in the content studio on 2 Dec 2026
 * (how-to-choose-a-crisis-communication-course), approved by Mark, and
 * published by the auto-publisher. Copy is word for word as approved.
 */
export const card = {
  slug: "crisis-communication-course",
  title: "How to Choose a Crisis Communication Course in Australia",
  summary:
    "How to compare crisis communication courses in Australia, from accredited units and university subjects to workshops and ongoing programs. Lyall Mercer on the questions to ask any provider and how to tell practice from theory.",
  readTimeMinutes: 12,
  tags: ["crisis communication course", "crisis communication", "crisis management training", "crisis preparedness"],
  seoTitle: "How to Choose a Crisis Communication Course | My PR Partner",
  seoDescription:
    "Comparing crisis communication courses in Australia? What each format suits, the questions to ask any provider and how to tell practice from theory.",
  heroImageAlt:
    "A small team works through a crisis communication exercise with laptops and briefing sheets in a bright Australian training room",
  heroPrompt:
    "Editorial photograph of a small team of Australian professionals in a bright training room working through a crisis communication exercise, laptops and printed briefing sheets on the table, a facilitator standing beside a whiteboard seen from behind, natural daylight, navy and teal palette, 16:9, no legible text, no logos, no face as the focus",
} as const;

export const doc: ArticleDoc = {
  slug: card.slug,
  lede: "The right crisis communication course depends on what you need it to do. If you need a formal qualification, choose an accredited unit or a university course. If you need your people ready to make decisions and communicate effectively under pressure, choose training built around practical learning, including realistic scenarios, statements drafted against the clock, feedback from people who have handled real crises, and enough time for the skills to stick. For many organisations, practical training is more relevant.",
  keywords: [
    "crisis communication course",
    "crisis communication course australia",
    "crisis communication training",
    "crisis management course",
    "free crisis management course",
    "crisis masterclass",
    "accredited crisis communication unit",
    "crisis communication stages",
  ],
  sections: [
    {
      id: "introduction",
      title: "Introduction",
      blocks: [
        {
          t: "p",
          text: "Search for a crisis communication course in Australia and you get an odd mix. Government training registers sit next to one-day workshops, university subjects, international video platforms and training offered by experienced practitioners. They are not all designed to achieve the same outcome, and price alone is rarely a reliable guide to what you're getting.",
        },
        {
          t: "p",
          text: "This guide sets out the main formats, what each is good for, the questions worth asking any provider and how to judge whether a course will change what your team actually does when something goes wrong.",
        },
      ],
    },
    {
      id: "key-takeaways",
      title: "Key takeaways",
      blocks: [
        {
          t: "p",
          text: "Before you compare providers, be clear on what you are buying. These are the points that matter most.",
        },
        {
          t: "ul",
          items: [
            "A qualification and a capability are different purchases. It's important to know which you need first.",
            "Practice often matters more than content. Look for scenarios, drafting under time pressure and feedback on your own work.",
            "Ask who teaches it. Crisis communication is best learned from people who have managed crises, not only studied them.",
            "Skills practised over months last longer than skills crammed into a single day.",
            "A good course covers the operational side of a crisis, not just the media side.",
            "The best value is the course your team will actually finish and use.",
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
          text: "The formats below overlap, but each one suits a different need. The right choice depends on whether you want a credential, a quick team briefing or lasting capability.",
        },
        {
          t: "table",
          head: ["Format", "Typical length", "Best for", "Watch out for"],
          rows: [
            [
              "One-day workshop",
              "Usually one day, in person or online",
              "Getting a team on the same page quickly",
              "Little time to practise, and skills fade without follow-up",
            ],
            [
              "Accredited unit (VET)",
              "Varies by provider",
              "A nationally recognised record of competency",
              "Assessed against a standard, not built around your organisation's risks",
            ],
            [
              "University short course or subject",
              "Several weeks to a semester",
              "Theory, research and career credentials",
              "Often light on live practice and feedback",
            ],
            [
              "Self-paced online course",
              "A few hours, on demand",
              "Individual awareness at low cost",
              "No feedback on your own decisions or drafts",
            ],
            [
              "Ongoing program",
              "Several months, with regular sessions",
              "Building judgement across a team over time",
              "Needs a steady commitment each month",
            ],
          ],
        },
      ],
    },
    {
      id: "qualification-or-capability",
      title: "Do you need a qualification or a capability?",
      blocks: [
        {
          t: "p",
          text: "This is the first decision you need to make, and your answer can save you a lot of time comparing courses.",
        },
        {
          t: "p",
          text: "A qualification proves that someone has met a defined standard. It matters if your role, your employer or a tender requires evidence of formal training. In that case, an accredited unit or a university course is the right path, and you should check that it is listed on the national training register or offered by a recognised institution.",
        },
        {
          t: "p",
          text: "A capability is different. It is your team's ability to recognise a crisis early, decide quickly, say the right thing to the right people and keep the organisation's trust while the facts are still unclear. A certificate on its own can't demonstrate capability. Practical experience can.",
        },
        {
          t: "p",
          text: "Many leaders searching for a crisis course are really looking for the second. They have seen another organisation stumble in public, or they've had a close call of their own, and they want their people ready. If that is you, judge every option by one question: will this change what my team does in the first hour of a real crisis?",
        },
      ],
    },
    {
      id: "what-should-a-course-teach",
      title: "What should a crisis communication course teach?",
      blocks: [
        {
          t: "p",
          text: "A useful course covers the decisions that sit behind the words. A media statement cannot be approved sensibly if nobody knows who owns the facts, who is managing the operational response or who has the final say.",
        },
        { t: "h3", text: "Telling an issue from a crisis" },
        {
          t: "p",
          text: (
            <>
              In the simplest terms, an issue is something that can usually be handled through
              normal management processes, while a crisis exceeds, or threatens to exceed, your
              usual capacity to respond. Getting{" "}
              <Link href="/issue-or-crisis" className={linkClass}>
                this distinction
              </Link>{" "}
              right protects you from two costly mistakes: treating a manageable complaint as a
              catastrophe and treating an escalating situation as though it is business as usual.
              A good course gives your team a shared way to make that call, so it does not come
              down to whoever is most anxious in the room.
            </>
          ),
        },
        { t: "h3", text: "Who decides, who speaks and who approves" },
        {
          t: "p",
          text: (
            <>
              Every crisis raises questions of ownership. Who leads the response? Who checks the
              facts? Who talks to staff, members, families, customers or regulators? Who signs off
              the public statement, and who steps in when that person is on a plane?{" "}
              <Link href="/articles/crisis-management-training" className={linkClass}>
                Training should answer these questions
              </Link>{" "}
              before the scenario starts. Otherwise the exercise tests confusion rather than
              capability.
            </>
          ),
        },
        { t: "h3", text: "Accuracy first" },
        {
          t: "p",
          text: "When criticism appears, the first question is not what you should say. It is whether the criticism is accurate. If it is, the next questions should focus on what has actually happened, who has been impacted and what the organisation can do about it. Communication can explain action, but it cannot substitute for it. A course that only teaches messaging, without this step, teaches people to defend things that should be fixed.",
        },
        { t: "h3", text: "Every public, not just the media" },
        {
          t: "p",
          text: "Journalists are one audience among many. Wherever possible, your internal publics (staff, volunteers, members and boards) should hear major organisational news directly from you, not through social media or a reporter. Customers, families, regulators, partners and the local community each need different information at different times. Good training helps your team map those publics (stakeholders) and practise writing for each of them.",
        },
        { t: "h3", text: "Working with legal advice" },
        {
          t: "p",
          text: "While legal and public relations advice must work together and support each other, it's important to remember they serve different purposes. A legal document protects a legal position. A public statement must also sound human, answer legitimate concerns and build trust. A practical course shows communicators how to work alongside lawyers and shows leaders how to weigh both kinds of advice. A useful test for any proposed statement is whether the legal risks outweigh the reputational risks of saying nothing or communicating differently. Both need to be considered when determining the best course of action.",
        },
        { t: "h3", text: "The first hour, emotion and trust" },
        {
          t: "p",
          text: "The early hours of a crisis can shape how an organisation is perceived and how the situation unfolds. Your team should leave a course able to produce a holding statement quickly, decide when silence is the better option and understand why logic alone rarely calms frightened or angry people. People need to feel safe and heard before they will listen to the facts.",
        },
        { t: "h3", text: "Recovery and review" },
        {
          t: "p",
          text: "A crisis does not end when the media moves on. Look for training that covers rebuilding trust, taking appropriate responsibility while managing legal and reputational risks, and a debrief that turns the experience into specific changes.",
        },
        { t: "cta", preset: "issue-or-crisis" },
      ],
    },
    {
      id: "practice-from-theory",
      title: "How to tell practice from theory",
      blocks: [
        {
          t: "p",
          text: "Most course descriptions sound practical, but that doesn't mean they are. These questions can help you distinguish between courses that deliver practical training and those that simply claim to.",
        },
        {
          t: "ul",
          items: [
            {
              lead: "Will participants make decisions with incomplete information?",
              text: "Real crises arrive in fragments. A scenario that hands out all the facts at once is a comprehension test.",
            },
            {
              lead: "Will they draft something and get feedback on it?",
              text: "Drafting holding statements, internal messages and responses to journalists, with opportunities for practitioner guidance and feedback, helps participants put their learning into practice.",
            },
            {
              lead: "Is the scenario relevant to your sector?",
              text: "A school, an industry association and a manufacturer face different risks and different publics.",
            },
            {
              lead: "Who designs and delivers it?",
              text: "Ask what crises the trainers have handled themselves, and in what kinds of organisations.",
            },
            {
              lead: "What happens after the session?",
              text: "Ask about follow-up, questions answered after the course, refreshers and updated material.",
            },
            {
              lead: "Does it cover the operational response?",
              text: (
                <>
                  <HeldLink href="/crisis-media-training" className={linkClass}>
                    Media skills
                  </HeldLink>{" "}
                  matter, but a course built entirely around dramatic interviews misses how most
                  crises begin: quietly, with an email, a complaint or an unusual phone call.
                </>
              ),
            },
            {
              lead: "Can your whole team do it together?",
              text: "Shared language across leaders, communications, HR and legal is half the value.",
            },
          ],
        },
        { t: "capture" },
      ],
    },
    {
      id: "who-should-teach",
      title: "Who should teach a crisis communication course?",
      blocks: [
        {
          t: "p",
          text: "Look for people who have done the work. Former journalists understand how a newsroom will treat your story and how quickly it moves. Crisis consultants have seen what happens when plans meet reality. Academics bring rigour and research, which is valuable, but on its own it rarely prepares someone for the moment a journalist rings with a 25-minute deadline.",
        },
        {
          t: "p",
          text: "The strongest programs combine a tested method with local context. An approach proven internationally still needs adapting to Australian media, Australian regulators and the way Australian audiences respond to organisations under pressure.",
        },
      ],
    },
    {
      id: "online-in-person-or-a-mix",
      title: "Online, in person or a mix?",
      blocks: [
        {
          t: "p",
          text: "In-person workshops create energy and let a team rehearse together in the same room. However, without ongoing reinforcement, participants may find it difficult to retain and apply everything learned in a single day.",
        },
        {
          t: "p",
          text: "Self-paced online courses are flexible and inexpensive, and they suit busy people in different locations. Their weakness is feedback: watching a video about holding statements is not the same as having yours critiqued.",
        },
        {
          t: "p",
          text: "A program that runs over months, with regular sessions, exercises and a chance to put questions to the presenters, sits between the two. It takes discipline to keep up, but it gives skills time to settle and lets people bring real situations from their own work into the learning.",
        },
      ],
    },
    {
      id: "how-much-should-it-cost",
      title: "How much should a crisis communication course cost?",
      blocks: [
        {
          t: "p",
          text: "Prices range from free online lessons to multi-day programs. The differences usually come down to a few things:",
        },
        {
          t: "ul",
          items: [
            "Access to experienced practitioners, live or through questions and answers",
            "How much of the content is tailored to your sector or region",
            "Length, and whether learning continues after the first session",
            "Group size, and whether a whole team can enrol together",
            "Workbooks, templates and resources you keep using afterwards",
          ],
        },
        {
          t: "p",
          text: "A fair comparison considers the depth of training, access to expertise, opportunities for practical application and the resources participants can continue using, rather than the headline price alone.",
        },
      ],
    },
    {
      id: "is-a-free-course-enough",
      title: "Is a free crisis management course enough?",
      blocks: [
        {
          t: "p",
          text: "A free course can give you useful vocabulary and a sense of the main ideas. It is a reasonable starting point for an individual who wants to understand the field.",
        },
        {
          t: "p",
          text: "What it usually cannot give you is feedback on your own decisions and drafts, or practice with the people you will actually be working alongside in a crisis. If your goal is a team that responds well, treat a free course as an introduction rather than preparation.",
        },
        { t: "cta", preset: "masterclass" },
      ],
    },
    {
      id: "where-the-crisis-masterclass-fits",
      title: "Where the Crisis Masterclass fits",
      blocks: [
        {
          t: "p",
          text: "The My PR Partner Crisis Masterclass is a 12-month online program for Australian organisations. It is built for PR and communications professionals, business and not-for-profit leaders, media spokespeople, and the marketing, HR and legal people who play a part in a crisis.",
        },
        {
          t: "p",
          text: (
            <>
              Each month brings a video session from the Crisis Ready® course presented by{" "}
              <Link href="/melissa-agnes" className={linkClass}>
                Melissa Agnes
              </Link>
              , tailored to the Australasian region, along with exercises, workbooks and resources.
              Alongside it are practical, reputation and crisis specific resources from Lyall Mercer
              and other specialists, plus a monthly Q&amp;A with Melissa and Lyall where you can
              bring your own questions. Everything is online and self-paced, and organisations can
              enrol a team or board together.
            </>
          ),
        },
        {
          t: "p",
          text: "Enrolment is an annual subscription of $340 a month (ex GST), or you can pay upfront and receive one month free. The Crisis Ready course is available in Australasia only through My PR Partner.",
        },
        {
          t: "p",
          text: (
            <>
              It is a capability program rather than an accredited qualification. If you need a
              formal credential for your career, an accredited unit or university course will serve
              you better. If you want your people ready to lead and communicate when it counts,{" "}
              <Link href="/crisis-masterclass" className={linkClass}>
                see what each month of the Crisis Masterclass covers
              </Link>
              .
            </>
          ),
        },
        { t: "cta", preset: "inside" },
      ],
    },
  ],
  faq: [
    {
      question: "What does crisis communication management involve?",
      answer:
        "It covers how an organisation shares information with its publics before, during and after a crisis. That includes deciding who speaks and who approves, preparing holding statements, keeping staff informed, working with the media and regulators, and rebuilding trust afterwards. It sits alongside the operational response, not apart from it.",
    },
    {
      question: "What are the stages of crisis communication?",
      answer:
        "Models vary. One widely used framework, the Crisis and Emergency Risk Communication (CERC) approach from the United States Centers for Disease Control and Prevention, describes five phases: pre-crisis, initial, maintenance, resolution and evaluation. Many organisations simplify this to before, during and after.",
    },
    {
      question: "What are the 3 Cs or 5 Cs of crisis communication?",
      answer:
        "You will see several versions of these lists, and they differ from author to author. Most include some form of care for the people affected, clarity, consistency and credibility. Treat them as useful reminders rather than a method.",
    },
    {
      question: "What is the difference between risk communication and crisis communication?",
      answer:
        "Risk communication helps people understand a possible threat and how to reduce it, often well before anything happens. Crisis communication happens when an event is under way or imminent, and it carries far more time pressure. Good training covers both, because what you say about risk before a crisis shapes whether people trust you during one.",
    },
    {
      question: "How long does it take to learn crisis communication?",
      answer:
        "The basics can be introduced in a day. Judgement takes longer. It builds through repeated practice, feedback and exposure to real cases, which is why spaced learning over several months tends to stick better than a single session.",
    },
    {
      question: "Can our whole leadership team do a course together?",
      answer:
        "Yes, and it is worth doing. When leaders, communications, HR and legal learn the same approach together, they make faster decisions in a real crisis because they already share a language for it. Ask any provider about group enrolment.",
    },
    {
      question: "Do we need a crisis plan before we do a course?",
      answer:
        "No. Many organisations use training to build or rewrite their plan. A course that includes scenario work will quickly show the gaps in an existing plan, which is often the most valuable result.",
    },
  ],
  references: [
    {
      name: "Australian Institute for Disaster Resilience, Managing organisational crises masterclass",
      href: "https://knowledge.aidr.org.au/resources/managing-organisational-crises-masterclass/",
    },
    {
      name: "Centers for Disease Control and Prevention, Crisis and Emergency Risk Communication (CERC) manual",
      href: "https://emergency.cdc.gov/cerc/manual/index.asp",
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
