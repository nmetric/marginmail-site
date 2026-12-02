"""Homepage copy, December 2026 redesign ("Your inbox, with room to think"; Ben picked it Dec 2). The thinking, the headline options and the pillars are in
content/messaging-2026-12.md; content/homepage.md mirrors these words. Change all three together.

Names in the pictures are fixture names: the Margins renders (Leo Park, Priya Raman, Erin Shaw, Keith Norris, Jordan Lee)
come from the approved boards (#2158, #2159); the Mac window is the Nora Castillo / Kiln & Co. fixture. Margins and agents
writing back over MCP are in beta and labeled so wherever they appear.
"""

HERO_LBL = 'Beta · Mac, iPhone and iPad'
HERO_H = 'Your inbox, with room to think.'  # Ben, Dec 2: picked over "Email with margins."
HERO_NOTE = 'you owe Leo, Wed'
HERO_SUB = ('MarginMail is mail and calendar for your Mac and iPhone, with margins for the work in between: what you owe, '
            'what you’re waiting on and what’s coming up. Your own AI and tools can write there too, and you stay in charge of the work.')
HERO_PRICE = '$49 a year or $4.99 a month after the beta. One price for Mac and iPhone.'
HERO_TAG = 'Margins · in beta'
PRIV_LINE = 'Just your email. No tracking.'
SMALL_LINE = 'Free during the beta · Mac and iPhone · Google and Microsoft accounts'

WHAT_IS = dict(lbl='What is MarginMail?',
    lead='MarginMail is an email and calendar app for Mac, iPhone and iPad, for Google and Microsoft accounts.',
    rest=(' It reads like the inbox you know. Around your mail it keeps margins: the asks, promises and dates in your conversations, '
          'each with a person and a day, closed when the reply or the file arrives. It doesn’t need to be your AI. Rules do the work '
          'with AI off, Apple Intelligence helps on your devices, and the assistant you already use can connect on your Mac to read '
          'and update what’s there. Only you send.'))

S_MARGINS = dict(lbl='Margins · in beta', h='The asks in your mail, marked like a page.',
    body=('When someone asks you for something, or you promise something, MarginMail underlines the sentence. One click marks it: '
          'a highlighter pass and a pencil bracket in the margin. Marks gather in <b>Margins</b> beside your calendar, by person and '
          'by day, and close themselves when the reply, the file or the yes arrives.'),
    # (section, what, who and when): the rows in the Margins render
    rows=[('You owe', 'Pricing for the 2027 renewal', 'Leo Park · you said Wednesday'),
          ('Waiting on', 'Signed W-9', 'Erin Shaw · today'),
          ('Coming up', 'Jordan Lee is free Wed 7–11', 'Hold it, AM or PM')],
    below=('Only today and overdue sit up front. The rest waits with its person and comes forward on its day. Anything that goes '
           'quiet asks <b>Let go?</b> once, and every close has Undo. Nothing is marked without you.'),
    note='done when Leo replies')

S_AGENTS = dict(lbl='For your own AI and tools · in beta', h='Still your AI. MarginMail is where the work shows up.',
    body=('MarginMail doesn’t try to be your assistant. It’s the source your assistant reads from, and the place its work lands. '
          'A small MCP server runs on your Mac, so Claude, ChatGPT or whichever agent you use can read your marks, meetings and '
          'people, and add to them: a summary on a meeting, a note on a person, a mark for a promise it found. Each change shows '
          'up in the margin with where it came from, and Undo.'),
    can=[('Reads', 'Your marks, meetings and people, and the conversations you allow.'),
         ('Writes', 'Summaries, notes and marks, each labeled with where it came from.'),
         ('Never', 'Sends, deletes or sets up rules. Only you send mail.')],
    chat='A chat scrolls away. A margin stays beside the mail and the meeting it’s about, where you’ll find it next time.',
    tiers=[('Rules', 'Asks, promises and dates, found with AI off.'),
           ('Apple Intelligence', 'A second look, on your Mac or iPhone.'),
           ('Your agent', 'Over MCP on your Mac, when you connect it.')],
    note='prep, 25 min out')

S_MAIL = dict(lbl='Mail and calendar', h='A familiar inbox, with your calendar beside it.',
    body=('MarginMail starts from the mail app you already know. Your calendar sits in the same window, invites answer with A, M '
          'or D, and <b>Done</b> moves a conversation out of your inbox. Everyone you write to has a page. New ideas show up once, '
          'where they help, and each one can be turned off in Settings.'),
    details=[('Split view', 'Inbox, message and today’s calendar side by side.'),
             ('Find a time', 'Type “Tuesday with Ava” and both calendars’ free times appear, when hers is shared with you.'),
             ('People and Companies', 'A page for everyone you write to: past conversations, meetings, notes and their local time.'),
             ('Introductions', 'First-time senders wait for a Welcome or a Not for me.'),
             ('Google and Microsoft', 'Gmail, Google Workspace, Microsoft 365 and Outlook.com in one inbox.'),
             ('iPhone and iPad', 'iPhone, iPhone Duo and iPad. Now puts your next meeting first. In beta.')],
    note='invites answer with A')

S_PRIV = dict(lbl='Privacy', h='Your mail stays between you and your provider.',
    body=('MarginMail talks to Google or Microsoft straight from your devices. Your marks, notes and people sync between them, '
          'encrypted so only your own devices can read them. The app has no analytics, so we can’t see how you use it.'),
    # Order matches marks.priv_icon: no tracking, pixels, read receipts, server, AI, your data.
    points=[('No analytics.', 'No usage tracking in the app. This site sets no cookies and counts visits anonymously on our own server.'),
            ('Trackers kept out.', 'Remote images are blocked by default, and hidden tracking pixels are stripped even when you load them.'),
            ('No read receipts.', 'MarginMail never adds read receipts or open tracking to the mail you send.'),
            ('Your mail never touches our server.', 'The one server we run, for instant alerts on iPhone, only ever hears “something new arrived”, never your mail. You can turn it off.'),
            ('AI on your terms.', 'Everything works with AI off. Your own assistant connects only if you set it up, and AI never sends. On iPhone, Siri sends only after reading your message back and hearing your yes.'),
            ('Your data, your account.', 'MarginMail’s own data is kept, encrypted, in your Google or Microsoft account. Your mail stays with your provider.')],
    note='pixels stay out')

S_PRICE = dict(lbl='Price', h='One price, with everything in it.',
    amount='$49 a year, or $4.99 a month.',
    body=('One purchase covers your Mac and your iPhone. There are no tiers and nothing upsold, and there’s no AI bill from us '
          'because you bring your own. It’s free while we’re in beta.'),
    items=['Mac, iPhone, iPhone Duo and iPad', 'Every feature, Margins included', 'Your own AI, on your own plan'],
    note='that’s the whole list')

CTA = dict(h='Join the MarginMail beta.',
           body='We’re letting people in a few at a time, on Mac and iPhone, so we can listen closely.')

FAQ = [
 ('What is MarginMail?', 'MarginMail is an email and calendar app for Mac, iPhone and iPad, for Google and Microsoft accounts. It keeps margins around your mail: what you owe, what you’re waiting on and what’s coming up, each with a person and a day. It works fully with AI off, and the AI you already use can connect to it on your Mac. AI never sends email.'),
 ('What are Margins?', 'Margins is where MarginMail keeps track of the work in your mail. When someone asks you for something, or you promise something, the sentence is underlined; one click marks it. Marks gather under You owe, Waiting on and Coming up, and close themselves when the reply, the file or the yes arrives. Margins is in beta now.'),
 ('Does MarginMail have its own AI?', 'MarginMail doesn’t try to be your AI. Rules find asks, promises and dates with AI off, and Apple Intelligence takes a second look on your device. If you use an assistant such as Claude or ChatGPT, it can connect to MarginMail over MCP on your Mac to read your marks, meetings and people and add summaries, notes and marks. You see each change, with Undo.'),
 ('Can MarginMail’s AI send emails for me?', 'No. Your assistant can read and add notes, marks and summaries, but it can’t send, delete or set up rules. Only you send mail. The one exception is Siri on iPhone, which sends a message you asked for only after reading it back and hearing your yes.'),
 ('Is there a MarginMail app for iPhone?', 'Yes. MarginMail for iPhone, iPhone Duo and iPad is in beta alongside the Mac app. On iPhone, Now puts your next meeting first, with what you owe the people in it. One purchase covers Mac and iPhone.'),
 ('How much does MarginMail cost?', 'MarginMail is free during the beta. After that it’s $49 a year or $4.99 a month, one price for Mac and iPhone with every feature included. There are no tiers, nothing upsold, and no AI bill from us, because you bring your own.'),
 ('Does MarginMail store my emails on its servers?', 'No. MarginMail connects to Google or Microsoft straight from your devices, so your mail stays with you and your provider. The one server we run sends instant alerts to your iPhone; it only hears that something new arrived, never your mail, and you can turn it off. MarginMail’s own data syncs encrypted in your Google or Microsoft account, so only your devices can read it.'),
 ('Is there a native Gmail app for Mac?', 'Google doesn’t make a Gmail app for the Mac; Gmail runs in a browser. MarginMail is a native Mac app built on the Gmail API, so your Gmail and Google Workspace accounts get real Mac windows, notifications and keyboard shortcuts, with your calendar and the people you write to in the same window. It works with Microsoft 365 and Outlook.com accounts too.'),
 ('Does MarginMail work with Outlook and Microsoft 365?', 'Yes. Choose Continue with Microsoft to add a Microsoft 365 work or school account, or a personal Outlook.com, Hotmail or Live account. Mail, calendar, contacts and attachments come straight from Microsoft, and Microsoft accounts work on their own or beside your Google accounts in one inbox.'),
 ('Can I see my email and calendar in one window?', 'Yes. Split view shows your inbox, the message and today’s calendar side by side. Answer invites with A, M or D and their email files itself. Find a time shows both calendars when the other person’s is shared with you, and places a hold when you pick.'),
 ('Does MarginMail use read receipts or tracking pixels?', 'No. MarginMail never adds read receipts or open tracking to the mail you send. It blocks remote images by default and strips hidden tracking pixels from mail you receive.'),
 ('What’s ready now, and what’s in beta?', 'Ready in the beta builds: mail and calendar for Google and Microsoft accounts, Split view, invites with A, M or D, Find a time, People and Companies, Introductions, Done, and the iPhone, iPhone Duo and iPad apps. Being built in the beta now: Margins (marks, You owe, Waiting on, Coming up, meeting prep and Now on iPhone) and agents adding to it over MCP. Pictures of Margins on this page are from the design, labeled in beta.'),
 ('What do I need to run MarginMail?', 'A Mac with macOS 26 or later, and an iPhone or iPad with iOS 26 or later for the mobile app. Apple Intelligence features need a device where it’s available and turned on. Everything else works without it.'),
 ('Is MarginMail the same as the Margin app for iPhone?', 'No. MarginMail is our own email and calendar app, built for Google and Microsoft accounts. It isn’t affiliated with other apps named Margin. Everything about MarginMail is on marginmail.ai.'),
 ('How do I join the beta?', 'Join the list on this page and we’ll email you when your invite is ready. We’re letting people in a few at a time so we can listen closely. Your email address is all we ask for, and the only email we’ll send is your invite.'),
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

FOOT_LINE = 'Your inbox, with room to think. Mail and calendar for Mac and iPhone, for Google and Microsoft accounts.'
FOOT_SMALL = 'Made with love for the Mac and iPhone. This site sets no cookies and doesn’t track you. We count visits anonymously on our own server, with no ads or third parties, and we honor Do Not Track. · © 2026 MarginMail™'
