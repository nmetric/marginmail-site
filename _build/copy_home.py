"""Homepage copy, December 2026 redesign ("Your inbox, with room to think"; Ben picked it Dec 2). The thinking, the headline options and the pillars are in
content/messaging-2026-12.md; content/homepage.md mirrors these words. Change all three together.

Names in the pictures are fixture names: the Margins renders (Leo Park, Priya Raman, Erin Shaw, Keith Norris, Jordan Lee)
come from the approved boards (#2158, #2159); the Mac window is the Nora Castillo / Kiln & Co. fixture. Margins and agents
writing back over MCP are in beta and labeled so wherever they appear.
"""

HERO_LBL = 'Beta · Mac, iPhone and iPad'
HERO_H = 'Your inbox, with room to think.'  # Ben, Dec 2: picked over "Email with margins."
HERO_NOTE = 'you owe Leo, Wed'
HERO_SUB = ('You said you’d send the deck Friday, and it’s Monday. MarginMail keeps what you owe, what you’re waiting on and '
            'what’s coming up in the margins of your mail and calendar, on Mac and iPhone. Your agents and tools can write there too, '
            'and you still control the work.')
HERO_PRICE = ''  # held until launch (Ben, Dec 2); the empty slot keeps the A/B price field working
HERO_TAG = 'Margins · in beta'

# The feature tabs in the hero (Ben, Dec 2: bring back the tabs/slideshow; Margins, mail + calendar, the CRM, Files, your own AI).
# (id, tab label, in beta?, one line, image key, alt, clip). clip: a name under /motion/video/ (<name>.webm, .mp4 and the .jpg
# poster, made by assets/motion/clips/export.sh) that plays while its tab is open; None keeps the still. The October clips show
# the old interface (capsule top bar, old Compose) and stay retired. Ben, Dec 2: "can we make animated gifs that show some of
# the features in action".
TABS = [
    ('margins', 'Margins', True, 'The things you said you’d do, and the things you’re waiting on, next to your calendar.',
     'marginmail-margins-you-owe-waiting-on',
     'Margins in MarginMail on a Mac, in beta: You owe lists Priya Raman’s venue contract, Leo Park’s 2027 renewal pricing, Maya Chen’s '
     'deck notes and Dana Ortiz’s vendor approval; Waiting on lists Sam Okafor, Erin Shaw and Keith Norris; Coming up runs the next '
     'days of meetings and time offers beside Wednesday’s calendar.', 'marginmail-margins-reader-beta'),
    ('mail', 'Mail + calendar', False, 'Setting up one meeting shouldn’t take three tabs. Your calendar sits beside your mail.',
     'marginmail-mac-email-calendar-split-view',
     'MarginMail on a Mac: Mail, People, Files and Calendar across the top; the sidebar with Inbox, Margins, Later, Done and the bundles; the inbox; Imogen Hale’s message from Kiln & Co. with her ask '
     'highlighted and a note in the reply bar, “Wants 30 min next week on scope”, with Find a time; today’s calendar on the right.',
     'marginmail-mail-calendar-find-a-time'),
    ('people', 'People', False, 'Who is this again? Their page has your last threads and what’s still open between you.',
     'marginmail-people-person-page',
     'Ava Lindqvist’s person page in MarginMail: Head of Brand at Saltmarsh Coffee, how you met, notes and anecdotes, a timeline of '
     'mail and meetings, contact details with her local time, tasks, and shared files.', 'marginmail-people-linked'),
    ('files', 'Files', False, 'That PDF from last month is in Files, with who sent it and the thread it came in.',
     'marginmail-files-view',
     'The Files view in MarginMail: attachments grouped by day, filtered by Receipts, Invoices, Travel, Photos, Scans and Documents, each '
     'with who sent it and the trip it belongs to.', 'marginmail-files-austin-trip'),
    ('ai', 'Your own AI', True, 'Your agent does the legwork in the margins. You decide what happens. It never sends.',
     'marginmail-margins-meeting-prep',
     'Meeting prep in MarginMail’s Margins, in beta: Offsite planning in 25 minutes, with the invite, the agenda, who’s coming, and for '
     'each person what you owe them and what you’re waiting on.', None),
]
# Each clip's own description (what happens in it) and its length in ms: the strip holds a clip's tab that long.
CLIP_ALT = {
    'marginmail-margins-reader-beta': (
        'Margins in the reader, in beta: in Keith Norris’s message about the QBR deck, his second ask is selected and marked; a '
        'highlighter wash and a pencil bracket appear, clicking the bracket slides the Margins drawer out with “You owe Keith” for '
        'the churn numbers and the renewal count, Not this removes the second, and the drawer slides back.'),
    'marginmail-mail-calendar-find-a-time': (
        'MarginMail on a Mac: Imogen Hale’s message asking for 30 minutes next week, today’s calendar beside it. The divider '
        'between them is dragged left to widen the calendar and back; Find a time in the reply bar shows next week’s free times '
        'for all three, Tuesday 1:00 PM is picked, and the reply starts with the time and a hold on the calendar.'),
    'marginmail-files-austin-trip': (
        'Files in MarginMail on a Mac: the Travel filter groups files by trip; Show trip on the Austin trip gathers its hotel '
        'folio and eight receipts from different emails, then the cards view lays them out with each amount.'),
    'marginmail-people-linked': (
        'People in MarginMail on a Mac: from Everyone, Priya Natarajan’s page with her notes, timeline and contact details; her '
        '“Re: Renewal: 2027 portfolio pricing” opens the thread in Mail; clicking her name there opens her card beside it with '
        'her open tasks, recent conversations and the files she sent; closing it brings the calendar back.'),
}
CLIP_MS = {'marginmail-people-linked': 10800, 'marginmail-margins-reader-beta': 11000, 'marginmail-mail-calendar-find-a-time': 13000, 'marginmail-files-austin-trip': 11000}
TABS_LABEL = 'MarginMail features'
PRIV_LINE = 'Just your email. No tracking.'
SMALL_LINE = 'Free during the beta · Mac and iPhone · Google and Microsoft accounts'

WHAT_IS = dict(lbl='What is MarginMail?',
    lead='MarginMail is an email and calendar app for Mac, iPhone and iPad. It works with Google and Microsoft accounts.',
    rest=(' It looks like the inbox you already use. The difference is the margins: when Keith asks for the churn numbers by Friday, '
          'that goes on a list with his name and the day, and it comes off when you send them. We don’t have to be your AI. '
          'We just have to be the source.'))

S_MARGINS = dict(lbl='Margins · in beta', h='You said you’d send the deck Friday. It’s Monday.',
    body=('Asks and promises get buried in threads. MarginMail underlines them as they come in. One click marks one, and it stays '
          'in <b>Margins</b>, next to the mail it came from, until it’s done.'),
    rows=[('You owe', 'Pricing for the 2027 renewal', 'Leo Park · you said Wednesday'),
          ('Waiting on', 'Signed W-9', 'Erin Shaw · today'),
          ('Coming up', 'Jordan Lee is free Wed 7–11', 'Hold it, AM or PM')],
    below=('You only see what’s due today or late. If a thread has gone quiet for two weeks, you get one <b>Let go?</b> '
           'instead of a list that never ends.'),
    note='done when Leo replies')

S_AGENTS = dict(lbl='Your own AI · in beta', h='A better way to work with your agents.',
    sub='They do the work. You see it in the margins, and you decide.',
    body=('Every app wants its AI to do the work for you: write your email, run your inbox, take your meeting notes. '
          'We think that’s backwards. You already have an agent, and it’s already connected to your other tools. '
          'Connect it to MarginMail too, and it keeps your margins up to date as you go. '
          'MarginMail is where you see it all, keep track of it, and decide what happens next.'),
    can=[('Reads', 'Marks, meetings, people, and the threads you allow.'),
         ('Writes', 'Summaries, notes and marks, labeled with where they came from.'),
         ('Never', 'Sends, deletes or makes rules. Sending is yours.')],
    tiers=[('Rules', 'Spot asks and dates with AI off.'),
           ('Apple Intelligence', 'Double-checks on your Mac or iPhone. Your data never leaves the device.'),
           ('Your agent', 'Connects over MCP to keep your calendar, inbox and to-dos up to date. Your context, your agent, and a better view of what’s next.')],
    note='prep, 25 min out')

S_MAIL = dict(lbl='Mail and calendar', h='Scheduling shouldn’t take twelve emails and three tabs.',
    body=('Your calendar sits right next to your email, in the same window. No switching apps. '
          'The thread you’re in shapes the calendar: who you’re meeting, when they’re free, the times you’ve already offered. '
          'Finding a time takes a glance instead of a dozen messages. Your inbox and your calendar, finally making sense together.'),
    details=[('Who is this again?', 'Everyone you email has a page: your last threads, what’s still open between you, and what time it is for them.'),
             ('Where’s that PDF from last month?', 'Files keeps every attachment with who sent it, and you can search what’s inside.'),
             ('Your inbox is mostly not people.', 'Newsletters and notifications wait in bundles, and new senders wait until you say Welcome.'),
             ('Gmail at work, Outlook at home?', 'Google and Microsoft accounts share one inbox.')],
    note='there’s your hour')

# The phone, in its own short section (Ben, Dec 2: the phone in the tab player only flickered). Three screens, rising in.
S_PHONE = dict(lbl='iPhone and iPad · in beta', h='Away from your desk.',
    body='Margins, mail and calendar come with you. What you mark on your phone is waiting on your Mac.',
    # (image key, caption, alt, in beta?)
    phones=[('marginmail-iphone-now', 'Now', 'Your next meeting, and what you owe the people in it.',
             'Now in MarginMail on iPhone, in beta: Offsite planning in 25 minutes, with what you owe Priya and Maya, then what’s due today.', True),
            ('marginmail-iphone-inbox', 'Inbox', 'The inbox you know, sorted by day.',
             'MarginMail’s inbox on iPhone, grouped by Today, Yesterday, This week and Earlier.', False),
            ('marginmail-iphone-search', 'Search', 'Emails, files and people from one box.',
             'Search in MarginMail on iPhone: recent searches, then people and files.', False)])

# The iPhone Duo, opened (Ben, Dec 2; his line, his exclamation). The picture is the approved board's open-Duo Now (in beta).
DUO = dict(line='Got a Duo? Unfold it and MarginMail is ready for you!',
           sub='Now on the left, the meeting on the right.',
           alt=('MarginMail on an open iPhone Duo, in beta: Now on the left page with Offsite planning and what’s due today; '
                'the meeting on the right with what you owe Priya, Maya and Sam.'))

S_PRIV = dict(lbl='Privacy', h='Your email is nobody else’s business.',
    body=('Plenty of mail apps run your mail through their own servers. MarginMail talks to Google or Microsoft straight from your '
          'devices, and there are no analytics in the app, so we couldn’t tell how you use it if we wanted to.'),
    # Order matches marks.priv_icon: no tracking, pixels, read receipts, server, AI, your data.
    points=[('No analytics.', 'Nothing in the app reports back. This site has no cookies and counts visits anonymously.'),
            ('Trackers kept out.', 'Remote images are off by default, and tracking pixels get stripped either way.'),
            ('No read receipts.', 'We never add them to mail you send.'),
            ('Our one server never sees your mail.', 'It sends instant alerts to your iPhone and only knows that something arrived. You can turn it off.'),
            ('AI on your terms.', 'It all works with AI off, and AI never sends. Siri on iPhone sends only after reading your message back and hearing you say yes.'),
            ('Your data, your account.', 'Your notes and marks sync encrypted through your own Google or Microsoft account.')],
    note='pixels stay out')

# No price is shown until launch (Ben, Dec 2). The section asks instead: an anonymous slider survey (POST /price on our own
# endpoint, waitlist/server.py), JS only, sent only on an explicit click, once per browser (localStorage flag, no cookie).
S_PRICE = dict(lbl='Price', h='Every feature, one price. No tiers, no nags, no upsells.',
    body='We haven’t set the price yet, and we’d rather ask than guess.',
    ask='Tell us what you’d pay.',
    hint='Slide to what a year of MarginMail is worth to you.',
    per_year='per year', per_month='per month', send='Send', thanks='Thanks, that helps.',
    dnt='Thanks. Your browser asks sites not to track it, so we didn’t record your answer.',
    fine='Share anonymously.',
    note='no wrong answers')

CTA = dict(h='Join the MarginMail beta.',
           body='We’re letting people in a few at a time, on Mac and iPhone, so we can talk to each of you.')

FAQ = [
 ('What is MarginMail?', 'An email and calendar app for Mac, iPhone and iPad, for Google and Microsoft accounts. It keeps track of what you owe people and what you’re waiting on, right next to your mail. It works with AI off, your own AI can connect to it, and AI never sends.'),
 ('What are Margins?', 'When someone asks you for something, or you promise something, MarginMail underlines it. Click and it’s marked. Marks show up in Margins under You owe, Waiting on or Coming up, and come off when the reply or the file arrives. Margins is in beta now.'),
 ('Does MarginMail have its own AI?', 'No, and that’s on purpose. Rules spot asks and dates with AI off, and Apple Intelligence double-checks on your device. If you use Claude, ChatGPT or another agent, it can connect over MCP on your Mac, read your marks and meetings, and add summaries and notes. You can undo anything it adds.'),
 ('Can MarginMail’s AI send emails for me?', 'No. Your agent can add notes, marks and summaries, but it can’t send, delete or make rules. The one exception is Siri on iPhone, which sends a message you asked for only after reading it back and hearing you say yes.'),
 ('Is there a MarginMail app for iPhone?', 'Yes. The iPhone, iPhone Duo and iPad apps are in beta along with the Mac app. On iPhone, Now shows your next meeting first, with what you owe the people in it.'),
 ('How much does MarginMail cost?', 'It’s free during the beta. We’ll share pricing before the beta ends, well before anything changes for you.'),
 ('Does MarginMail store my emails on its servers?', 'No. Your devices talk to Google or Microsoft directly. The one server we run sends instant alerts to your iPhone. It only knows that something arrived, never what, and you can turn it off. Your notes and marks sync encrypted through your own Google or Microsoft account.'),
 ('Is there a native Gmail app for Mac?', 'Google doesn’t make one; Gmail runs in a browser. MarginMail is a native Mac app built on the Gmail API, with real Mac windows and notifications, and your calendar in the same window. It does Microsoft 365 and Outlook.com too.'),
 ('Does MarginMail work with Outlook and Microsoft 365?', 'Yes. Choose Continue with Microsoft for a work or school account, or a personal Outlook.com, Hotmail or Live account. It works on its own or next to your Google accounts in one inbox.'),
 ('Can I see my email and calendar in one window?', 'Yes. Split view puts your inbox, the message and today’s calendar side by side, so you can answer an invite without leaving the thread. Find a time shows when you’re both free if the other person shares their calendar.'),
 ('Does MarginMail use read receipts or tracking pixels?', 'No. It never adds read receipts to what you send, and it blocks remote images and strips tracking pixels in what you get.'),
 ('What’s ready now, and what’s in beta?', 'Ready in the beta builds: mail and calendar for Google and Microsoft, Split view, invites answered in place, Find a time, People, Files, Introductions, Done, and the iPhone, iPhone Duo and iPad apps. Still being built: Margins (marks, You owe, Waiting on, Coming up, meeting prep, Now on iPhone) and agents writing back over MCP. The Margins pictures here come from the design and are labeled in beta.'),
 ('What do I need to run MarginMail?', 'A Mac on macOS 26 or later, and an iPhone or iPad on iOS 26 or later. Apple Intelligence features need a device that has it turned on. Everything else works without it.'),
 ('Is MarginMail the same as the Margin app for iPhone?', 'No. MarginMail is our own email and calendar app, and it isn’t related to other apps called Margin.'),
 ('How do I join the beta?', 'Put your email in above and we’ll write when your invite is ready. We’re letting people in a few at a time. Your invite is the only email we’ll send.'),
]

TOUR = dict(  # Oct 17: the hero product tour, A/B hero `tour` (chapter labels under the window). Off since Nov 30; the old UI.
    label='MarginMail product tour', replay='Replay',
    beats=[
        ('words', 'Live words', 'MarginMail’s floating composer over the inbox. As Nora writes to Marco, “Tuesday with Ava”, “the pricing deck” and '
         '“I’ll send the signed quote by Friday” get a pencil underline, and the margin shows when she and Ava are both free on Tuesday, '
         'the attached pricing deck and the promise.'),
        ('invite', 'Invites', 'An invitation from Lena Brandt arrives and the calendar opens on the week. The unanswered invite, Saltmarsh shoot '
         'walkthrough on Thursday at 11, looks different; pressing A accepts it.'),
        ('time', 'Find a time', 'Finding a time for Saltmarsh label review: your calendar, Ava’s and Marco’s side by side for Thursday. The hour '
         'everyone is free, 12 to 1, is circled and a hold is placed.'),
        ('wide', 'Wider calendar', 'The calendar beside the inbox is dragged wider and changes from one day to three: Tuesday, Wednesday and Thursday.'),
        ('stack', 'The stack', 'The Margins stack beside the calendar. The top card, a follow-up to Ava with no reply in 6 days, turns over to show '
         'its email, then is dragged right to Done.'),
        ('people', 'People', 'Ava Lindqvist’s page: Head of Brand at Saltmarsh Coffee, grouped with everyone at saltmarshcoffee.com, with her local '
         'time, recent conversations, meetings and tasks.'),
    ])

# The 2-minute video tour (Oct 17) still has its watch page, /tour/, but the Dec redesign no longer links it from the
# homepage or the footer: it shows the October interface (the Mail/Split pill, the card stack). Re-record before linking it again.
VIDEO_TOUR = dict(
    label='See MarginMail in action',
    link='Watch the 2-minute tour',
    title='MarginMail in two minutes',
    description=('A two-minute tour of MarginMail, a native Mac email app for Gmail: notes in the reply bar, live words that '
                 'find a time as you type, invites you answer with one key, the Margins stack and a page for everyone you write to.'),
    close='Close',
)
VIDEO_LINKED = False  # homepage link and footer link to /tour/
VIDEO_CHAPTERS = [
    ('What MarginMail is', 1),
    ('Notes on what needs you', 3),
    ('Live words as you write', 5),
    ('A page for everyone you write to', 9),
    ('Invites and free times', 12),
    ('The Margins stack', 17),
    ('Write it', 20),
    ('Done and the back of the stack', 24),
    ('Privacy', 27),
    ('Join the beta', 30),
]

FOOT_LINE = 'Your inbox, with room to think. Mail and calendar for Mac and iPhone.'
FOOT_SMALL = 'Made with love for the Mac and iPhone. This site sets no cookies and doesn’t track you. We count visits anonymously on our own server, with no ads or third parties, and we honor Do Not Track. · © 2026 MarginMail™'

# ---- Moments (Ben, Dec 2: "ah hah moments that are fun and bring a smile"). Short, plain words; the pictures do the work.
# The Margins scroll story: Keith's ask gets marked, lands on the list, and comes off when the reply goes out.
STORY = dict(
    sr=('An example: Keith Norris writes “Can you send the churn numbers by Friday?”. MarginMail highlights the sentence and '
        'brackets it in the margin, it goes on the You owe list as “Keith · Churn numbers · Fri”, you reply with the file, '
        'and the item closes: “Done when you sent the numbers.”'),
    from_='Keith Norris', subject='QBR deck: CS section', time='9:41 AM',
    before='Hi Nora, I added the churn cohort slide.', ask='Can you send the churn numbers by Friday?',
    after='I want to lock the deck Monday.', sign='Thanks, Keith',
    reply='Here are Q3 and Q4.', file='churn-q3-q4.xlsx', sent='Sent',
    list_h='You owe', others=[('Priya Raman', 'Sign the venue contract', 'Tue')],
    item=('Keith Norris', 'Churn numbers', 'Fri'), done='Done when you sent the numbers',
    caps=['Keith asks for something.', 'MarginMail notices the ask.', 'One click marks it.',
          'It goes on your list, with his name and the day.', 'You send the numbers.', 'It comes off by itself.'],
)
LETGO = dict(row=('Waiting on', 'Venue deposit refund', 'Harbor Hall · quiet for two weeks'),
             ask='Let go?', gone='Let go', undo='Undo')
HOLD = dict(day='Tue', date='Dec 8', other='Standup', who='Ava · scope', held='Held', done='Confirmed · invite sent',
            sr='A calendar hold for Ava at 10:00 turns into a confirmed meeting once she picks the time.')
AGENT_NOTE = dict(thread='Offsite planning', when='Thu 10:30', line='Venue, room plan, catering numbers.',
                  by='by your assistant',
                  text='Venue’s locked for March 12–14. Priya sends the contract Thursday. You owe her the room plan.',
                  send='Send', tip='Only you send.')
EGG_NOTE = 'there’s always room'
