# Arguments

Here are all the available command line arguments:

### header-1-effects

Effects to apply to headers (Level 1). bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "bold"

Type: str

---

### header-2-effects

Effects to apply to headers (Level 2). bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "bold"

Type: str

---

### header-3-effects

Effects to apply to headers (Level 3). bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "bold"

Type: str

---

### header-4-effects

Effects to apply to headers (Level 4). bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "bold"

Type: str

---

### header-5-effects

Effects to apply to headers (Level 5). bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "bold"

Type: str

---

### header-6-effects

Effects to apply to headers (Level 6). bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "bold"

Type: str

---

### version

Check the version of the program

Action: version

---

### language

Set the language of the interface: english, spanish, russian, japanese, italian, french, german, chinese, vietnamese, korean, portuguese, turkish, hindi, polish, indonesian

Default: "english"

Type: str

---

### top-button

Add a custom button to the top row. Format: 'Label command [color]'. Can be used multiple times

Action: append

Type: str

---

### no-separate-logs

Don't use separator in logs

Action: store_false

---

### no-separate-uploads

Don't use separator in uploads

Action: store_false

---

### no-command-history

Don't include commands when cycling input history

Action: store_false

---

### no-scroller-buttons

Don't show left and right scroller buttons

Action: store_false

---

### no-clean-names

Don't change names when saving files

Action: store_false

---

### no-files-logs

Don't show files in logs

Action: store_false

---

### no-files-uploads

Don't show files in uploads

Action: store_false

---

### extra-info-logs

Show extra info in logs

Default: False

Action: store_true

---

### extra-info-uploads

Show extra info in uploads

Default: False

Action: store_true

---

### no-quote-used-words

Don't add quotes to used words

Action: store_false

---

### no-tabs-wheel

Don't enable mousewheel events on the tabs bar

Action: store_false

---

### no-shorten-paths

Don't shorten paths like model file names

Action: store_false

---

### no-display-wheel

Don't enable mousewheel events on the display

Action: store_false

---

### no-tooltips

Don't show tooltips

Action: store_false

---

### no-name-menu

Don't show a menu when clicking the user names

Action: store_false

---

### no-word-menu

Don't show a menu when clicking special words

Action: store_false

---

### no-email-menu

Don't show a menu when clicking emails

Action: store_false

---

### no-url-menu

Don't show a menu when clicking URLs

Action: store_false

---

### no-link-menu

Don't show a menu when clicking links

Action: store_false

---

### no-path-menu

Don't show a menu when clicking paths

Action: store_false

---

### no-list-menu

Don't show a menu when clicking list chars

Action: store_false

---

### no-scrollbars

Don't show scrollbars

Action: store_false

---

### no-colors

Don't show user colors

Action: store_false

---

### no-avatars

Don't show user avatars

Action: store_false

---

### no-names

Don't show user names

Action: store_false

---

### no-keyboard

Disable keyboard shortcuts

Action: store_false

---

### no-taps

Disable double ctrl taps

Action: store_false

---

### wrap-tabs

Enable tab wrapping

Default: False

Action: store_true

---

### no-wrap-menus

Disable menu wrapping

Action: store_false

---

### no-tabs

Don't show the tab bar

Action: store_false

---

### no-empty

Don't save empty conversations

Action: store_false

---

### no-bottom

Don't show the Bottom button

Action: store_false

---

### no-bottom-autohide

Don't autohide the Bottom button

Action: store_false

---

### no-reorder

Disable tab reordering by dragging

Action: store_false

---

### no-tab-highlight

Don't highlight the tab when streaming

Action: store_false

---

### no-limit-tokens

Don't limit the tokens in the prompt

Action: store_false

---

### no-commands

Disable commands when typing on the input

Action: store_false

---

### no-intro

Don't print the intro in conversations

Action: store_false

---

### no-header

Don't print the header in conversations

Action: store_false

---

### no-disable-buttons

Don't disable buttons based on state

Action: store_false

---

### no-clean-slate

Don't make a new tab when starting with an input

Action: store_false

---

### no-model-feedback

Don't show model feedback when loading

Action: store_false

---

### no-log-feedback

Don't show feedback when saving logs

Action: store_false

---

### no-emojis

Don't use emojis

Action: store_false

---

### no-input-memory

Don't remember input words

Action: store_false

---

### no-write-button

Don't show the textbox button

Action: store_false

---

### no-wrap-textbox

Don't wrap the textbox text

Action: store_false

---

### no-log-errors

Don't log error messages to a file

Action: store_false

---

### no-time

Don't show the loading time at startup

Action: store_false

---

### no-gestures

Don't enable mouse gestures

Action: store_false

---

### no-increment-logs

Always use the file name, don't increment with numbers

Action: store_false

---

### no-confirm-close

No need to confirm closing tabs

Action: store_false

---

### no-confirm-clear

No need to confirm clearing conversations

Action: store_false

---

### no-confirm-delete

No need to confirm deleting items

Action: store_false

---

### no-auto-bottom

Don't scroll to the bottom when loading tabs

Action: store_false

---

### no-auto-scroll

Don't scroll to the bottom as new text arrives

Action: store_false

---

### no-auto-scroll-anchor

Don't stop auto-scrolling when the response reaches the top of the viewport

Action: store_false

---

### auto-scroll-response

Scroll to the response point when thinking is done

Default: False

Action: store_true

---

### no-fill-prompt

Don't fill the text input prompt in some cases when empty

Action: store_false

---

### no-keywords

Don't do keyword replacements like ((now))

Action: store_false

---

### no-auto-name

Don't auto-name tabs based on input

Action: store_false

---

### no-tab-double-click

Open new tabs on double click

Action: store_false

---

### no-labels

Don't show the labels

Action: store_false

---

### no-syntax-highlighting

Don't apply syntax highlighting to snippets

Action: store_false

---

### no-autoscroll

Don't show the auto-scroll button

Action: store_false

---

### no-dim

Don't dim the display when dialogs or menus are open

Action: store_false

---

### tab-scroll-change

Change tabs when using the scroller buttons of the tab bar

Default: False

Action: store_true

---

### tab-wheel-change

Change tabs when using the mousewheel on the tab bar

Default: False

Action: store_true

---

### concat-logs

Concat logs when saving multiple conversations

Default: False

Action: store_true

---

### ascii-logs

Escape non-ascii chars in json logs

Default: False

Action: store_true

---

### use-both

Use user and AI text when using items

Default: False

Action: store_true

---

### open-on-log

Open program automatically on log

Default: False

Action: store_true

---

### separators

Show separators between items

Default: False

Action: store_true

---

### console

Enable the interactive console

Default: False

Action: store_true

---

### temporary

Don't save the session

Default: False

Action: store_true

---

### clean

Don't load the session at startup

Default: False

Action: store_true

---

### no-avatars-logs

Don't show avatars in logs

Action: store_false

---

### no-avatars-uploads

Don't show avatars in uploads

Action: store_false

---

### no-pdf-prompts

Don't include user prompts in PDF

Action: store_false

---

### no-pdf-details

Don't include details in PDF

Action: store_false

---

### no-pdf-feedback

Don't show feedback on PDF

Action: store_false

---

### pdf-thoughts

Include thoughts in PDF

Default: False

Action: store_true

---

### no-pdf-open

Don't open PDF automatically

Action: store_false

---

### durations

Show the amount of seconds that took to produce a response

Default: False

Action: store_true

---

### item-numbers

Add numbers to each message

Default: False

Action: store_true

---

### scroll-percentage

Show scroll percentage on the Go To Bottom button

Default: False

Action: store_true

---

### scroll-percentage-reverse

Show scroll percentage on the Go To Bottom button (reversed)

Default: False

Action: store_true

---

### display-mode

Only show the display. This is a preset that sets other arguments

Default: False

Action: store_true

---

### compact

Start in compact mode

Default: False

Action: store_true

---

### no-exit

Disable exit commands

Default: False

Action: store_true

---

### force

Allow opening multiple instances

Default: False

Action: store_true

---

### no-confirm-exit

Don't show confirm exit dialog

Action: store_false

---

### compact-top

Hide the top frame in compact mode

Default: False

Action: store_true

---

### compact-details-1

Hide the first details frame in compact mode

Default: False

Action: store_true

---

### compact-details-2

Hide the second details frame in compact mode

Default: False

Action: store_true

---

### compact-input

Hide the input frame in compact mode

Default: False

Action: store_true

---

### maximize

Maximize the window on start

Default: False

Action: store_true

---

### tab-numbers

Show numbers in the tab bar

Default: False

Action: store_true

---

### alt-palette

Show commands instead of descriptions in the palette

Default: False

Action: store_true

---

### console-vi

Use vi mode in the console

Default: False

Action: store_true

---

### tabs-always

Always show the tab bar even if only one tab

Default: False

Action: store_true

---

### verbose

Make the model verbose when streaming

Default: False

Action: store_true

---

### quiet

Don't show some messages

Default: False

Action: store_true

---

### listen

Listen for changes to the stdin file

Default: False

Action: store_true

---

### sticky

Make the window always on top

Default: False

Action: store_true

---

### short-labels

Use the short version of labels

Default: False

Action: store_true

---

### short-buttons

Use the short version of buttons

Default: False

Action: store_true

---

### errors

Show error messages

Default: False

Action: store_true

---

### tab-tooltip-length

Max length for tab tooltips

Default: 235

Type: int

---

### border-size

The size of the border

Default: 5

Type: int

---

### autoscroll-delay

The delay in ms for each auto scroll tick

Default: 2000

Type: int

---

### console-height

Reserve these number of rows for the console

Default: 3

Type: int

---

### width

Width of the window

Default: 0

Type: int

---

### height

Height of the window

Default: 0

Type: int

---

### max-tabs

Max number of tabs to keep open. 0 to disable

Default: 100

Type: int

---

### max-tab-width

Max number of characters to show in a tab name

Default: 0

Type: int

---

### ordered-char

Character to use on ordered lists

Default: "."

Type: str

---

### unordered-char

Character to use on unordered lists

Default: "•"

Type: str

---

### config

Name or path of a config file to use

Default: [Empty string]

Type: str

---

### session

Name or path of a session file to use

Default: [Empty string]

Type: str

---

### on-log

Program to execute when saving any log file

Default: [Empty string]

Type: str

---

### on-log-text

Program to execute when saving a text log file

Default: [Empty string]

Type: str

---

### on-log-json

Program to execute when saving a JSON log file

Default: [Empty string]

Type: str

---

### on-log-markdown

Program to execute when saving a markdown log file

Default: [Empty string]

Type: str

---

### log-signal

Signal to run when saving any log file

Default: [Empty string]

Type: str

---

### max-text-insert

Max length of text to insert to the output. 0 to disable

Default: 0

Type: int

---

### log-signal-text

Signal to run when saving a text log file

Default: [Empty string]

Type: str

---

### log-signal-json

Signal to run when saving a json log file

Default: [Empty string]

Type: str

---

### log-signal-markdown

Signal to run when saving a markdown log file

Default: [Empty string]

Type: str

---

### on-copy

Command to execute when copying text

Default: [Empty string]

Type: str

---

### file

Path to a file to use at startup. Can be used multiple times

Action: append

Type: str

---

### fourget-instance

4get instance to use for search. Can be used multiple times

Action: append

Type: str

---

### f1

Command to assign to the F1 key

Default: "/help"

Type: str

---

### f2

Command to assign to the F2 key

Default: "/findprev"

Type: str

---

### f3

Command to assign to the F3 key

Default: "/findnext"

Type: str

---

### f4

Command to assign to the F4 key

Default: "/close"

Type: str

---

### f5

Command to assign to the F5 key

Default: "/reset"

Type: str

---

### f6

Command to assign to the F6 key

Default: "/delete"

Type: str

---

### f7

Command to assign to the F7 key

Default: "/clear"

Type: str

---

### f8

Command to assign to the F8 key

Default: "/compact"

Type: str

---

### f9

Command to assign to the F9 key

Default: "/autoscroll"

Type: str

---

### f10

Command to assign to the F10 key

Default: "/logtext"

Type: str

---

### f11

Command to assign to the F11 key

Default: "/fullscreen"

Type: str

---

### f12

Command to assign to the F12 key

Default: "/list"

Type: str

---

### shift-f1

Command to assign to the Shift + F1 key

Default: "/commands"

Type: str

---

### shift-f2

Command to assign to the Shift + F2 key

Default: [Empty string]

Type: str

---

### shift-f3

Command to assign to the Shift + F3 key

Default: "/findprev"

Type: str

---

### shift-f4

Command to assign to the Shift + F4 key

Default: [Empty string]

Type: str

---

### shift-f5

Command to assign to the Shift + F5 key

Default: "/upload"

Type: str

---

### shift-f6

Command to assign to the Shift + F6 key

Default: [Empty string]

Type: str

---

### shift-f7

Command to assign to the Shift + F7 key

Default: [Empty string]

Type: str

---

### shift-f8

Command to assign to the Shift + F8 key

Default: [Empty string]

Type: str

---

### shift-f9

Command to assign to the Shift + F9 key

Default: "/autoscrollup"

Type: str

---

### shift-f10

Command to assign to the Shift + F10 key

Default: "/logjson"

Type: str

---

### shift-f11

Command to assign to the Shift + F11 key

Default: [Empty string]

Type: str

---

### shift-f12

Command to assign to the Shift + F12 key

Default: "/last"

Type: str

---

### input

Prompt the AI automatically with this input when starting the program

Default: [Empty string]

Type: str

---

### uselink

Add a custom uselink to the intro

Action: append

Type: str

---

### filelink

Chars to use as filelink delimeters

Default: "$$"

Type: str

---

### commandlink

Chars to use as commandlink delimeters

Default: "$^"

Type: str

---

### scriptlink

Chars to use as scriptlink delimeters

Default: "@$"

Type: str

---

### tablink

Chars to use as tablink delimeters

Default: "%|"

Type: str

---

### promptlink

Chars to use as promptlink delimeters

Default: "%@"

Type: str

---

### alias

Define an alias to run commands. Format is "[name] [commands]"

Action: append

Type: str

---

### trigger

Convert this exact text to something else. Format is "[trigger] = [value]"

Action: append

Type: str

---

### task

Define a task to run periodically. Format is "[seconds] [commands] [/now (optional)]

Action: append

Type: str

---

### custom-prompt

Custom prompts to use in the word menu. Format is "[word] = what is ((words))?"

Action: append

Type: str

---

### gestures-threshold

Threshold in pixels for mouse gestures

Default: 20

Type: int

---

### gestures-left

Command to execute on left gesture

Default: "/left"

Type: str

---

### gestures-right

Command to execute on right gesture

Default: "/right"

Type: str

---

### gestures-up

Command to execute on up gesture

Default: "/top"

Type: str

---

### gestures-down

Command to execute on down gesture

Default: "/bottom"

Type: str

---

### scroll-pixels

How many pixels to scroll the display up or down

Default: 100

Type: int

---

### no-smooth-scroll

Don't smoothly scroll instead of jumping pixels

Action: store_false

---

### no-smooth-autoscroll

Don't use smooth scrolling for autoscroll

Action: store_false

---

### smart-scroll

Scroll by whole lines instead of pixels for a cleaner view

Default: False

Action: store_true

---

### smart-scroll-lines

Number of lines to use for the smart scroll

Default: 2

Type: int

---

### auto-name-length

Max char length for auto tab names

Default: 30

Type: int

---

### old-tabs-minutes

Consider a tab old after these minutes (using last modified date)

Default: 60

Type: int

---

### max-list-items

Max number of items in context menu lists

Default: 50

Type: int

---

### list-item-width

Max characters for the text of list items

Default: 100

Type: int

---

### drag-threshold

The higher the number the less sensitive the tab dragging will be

Default: 90

Type: int

---

### delay

Delay in seconds between each print when streaming

Default: 0.1

Type: float

---

### format-pause

Seconds to pause Markdown parsing after manual scrolling

Default: 2.0

Type: float

---

### command-prefix

Character used to prefix commands like /

Default: "/"

Type: str

---

### andchar

Character used to join commands like &

Default: "&"

Type: str

---

### autorun

Run this command at startup

Default: [Empty string]

Type: str

---

### help-prompt

What text to use for the help prompt

Default: "I need help!"

Type: str

---

### explain-prompt

What text to use for the explain prompt

Default: "Explain ((words))"

Type: str

---

### new-prompt

What text to use for the new prompt

Default: "Tell me about ((words))"

Type: str

---

### elaborate-prompt

What text to use for the elaborate prompt

Default: "Elaborate on ((words))"

Type: str

---

### like-prompt

What text to use for the like reaction prompt

Default: "I liked your last response :)"

Type: str

---

### dislike-prompt

What text to use for the dislike reaction prompt

Default: "I disliked your last response :("

Type: str

---

### role-user-text

Text to show for the user role label

Default: "**User:**"

Type: str

---

### role-assistant-text

Text to show for the assistant role label

Default: "**Assistant:**"

Type: str

---

### role-system-text

Text to show for the system role label

Default: [Empty string]

Type: str

---

### input-memory-min

Minimum number of characters for input words to be remembered

Default: 5

Type: int

---

### input-memory-max

Maximum number of characters for input words to be remembered

Default: 30

Type: int

---

### input-memory-max-items

Maximum number of input memory items to remember

Default: 1000

Type: int

---

### list-item-max-length

Maximum length of the text of list items

Default: 5000

Type: int

---

### listen-file

Path to the file for the listener. By default it uses /tmp/mlt_[program].input

Default: [Empty string]

Type: str

---

### commandoc

Make the commandoc and save it on this path

Default: [Empty string]

Type: str

---

### argumentdoc

Make the argumentdoc and save it on this path

Default: [Empty string]

Type: str

---

### keyboardoc

Make the keyboardoc and save it on this path

Default: [Empty string]

Type: str

---

### scriptdoc

Make the scriptdoc and save it on this path

Default: [Empty string]

Type: str

---

### after-stream

Execute this command after streaming a response

Default: [Empty string]

Type: str

---

### markdown

Define where to apply markdown formatting

Default: "both"

Choices: "user", "ai", "both", "none"

Type: str

---

### browser

Open links with this browser

Default: [Empty string]

Type: str

---

### file-manager

Open files with this file manager

Default: [Empty string]

Type: str

---

### font-diff

Add or subtract this from font sizes

Default: 0

Type: int

---

### menu-font-diff

Add or subtract this from menu font sizes

Default: 0

Type: int

---

### dialog-title-font-diff

Add or subtract this from dialog title font sizes

Default: 0

Type: int

---

### snippets-font

The font to use in snippets

Default: "monospace"

Type: str

---

### program-text

Use this program as default for the prog text command

Default: [Empty string]

Type: str

---

### program-json

Use this program as default for the prog json command

Default: [Empty string]

Type: str

---

### program-markdown

Use this program as default for the prog markdown command

Default: [Empty string]

Type: str

---

### program

Use this program as default for the progtext and progjson commands

Default: [Empty string]

Type: str

---

### emoji-storage

Emoji to show when saving a log

Default: "💾"

Type: str

---

### name-mode

What mode to use when naming new tabs

Default: "random"

Choices: "random", "noun", "empty"

Type: str

---

### arrow-mode

What to do on up and down arrows

Default: "history"

Choices: "history", "scroll"

Type: str

---

### summarize-prompt

The instruction to tell the AI to summarize a conversation

Default: "Summarize this, without addressing me. Take into account the whole text, not just the last part. Use the same language as the provided text, not necessarily english."

Type: str

---

### summarize-model

Force a specific model when using the Summarize feature

Default: [Empty string]

Type: str

---

### markdown-table

Markdown mode for tables

Default: "ai"

Type: str

---

### markdown-snippets

Markdown mode for snippets

Default: "ai"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-ordered

Markdown mode for ordered lists

Default: "ai"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-unordered

Markdown mode for unordered lists

Default: "ai"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-italic-asterisk

Markdown mode for italic with one asterisk

Default: "ai"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-italic-underscore

Markdown mode for italic with one underscore

Default: "ai"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-bold-asterisk

Markdown mode for bold with asterisk

Default: "ai"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-bold-underscore

Markdown mode for bold with underscores

Default: "ai"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-tablink

Markdown mode for text between tab markers

Default: "ai"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-scriptlink

Markdown mode for text between script markers

Default: "ai"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-highlight

Markdown mode for highlights

Default: "ai"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-quote

Markdown mode for quotes

Default: "both"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-email

Markdown mode for emails

Default: "both"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-url

Markdown mode for URLs

Default: "both"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-filelink

Where to parse filelink

Default: "ai"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-commandlink

Where to parse commandlink

Default: "ai"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-promptlink

Where to parse promptlink

Default: "ai"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-link

Markdown mode for links like [Click here](https://example.com)

Default: "ai"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-path

Markdown mode for paths

Default: "both"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-header

Markdown mode for headers

Default: "ai"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-separator

Markdown mode for separators

Default: "ai"

Choices: "user", "ai", "both", "none"

Type: str

---

### markdown-join

Join multiple lines into a single line separated by a char

Default: "none"

Type: str

---

### markdown-clean

Collapse multiple empty lines into one

Default: "none"

Type: str

---

### markdown-think

Add effects to think tokens

Default: "ai"

Type: str

---

### markdown-roles

Add effects to role tokens

Default: "ai"

Type: str

---

### on-shift-middle-click

Commands to run when shift middle clicking the display

Default: [Empty string]

Type: str

---

### on-ctrl-middle-click

Commands to run when ctrl middle clicking the display

Default: [Empty string]

Type: str

---

### on-ctrl-shift-middle-click

Commands to run when ctrl shift middle clicking the display

Default: [Empty string]

Type: str

---

### profile

The profile to save the files

Default: "main"

Type: str

---

### border-color

The color of the border around the window

Default: [Empty string]

Type: str

---

### title

Use a specific title for the window

Default: [Empty string]

Type: str

---

### icon

Use a specific icon for the window. png or gif

Default: [Empty string]

Type: str

---

### portrait

Path to an image for the portrait of the AI

Default: [Empty string]

Type: str

---

### ordered-spacing

How to space between ordered list items

Default: "auto"

Choices: "auto", "never", "always"

Type: str

---

### unordered-spacing

How to space between unordered list items

Default: "auto"

Choices: "auto", "never", "always"

Type: str

---

### response-file

Save the latest response to this file

Default: [Empty string]

Type: str

---

### llama-server

URL for the llama server API

Default: [Empty string]

Type: str

---

### response-program

Run a program with the latest response as the argument

Default: [Empty string]

Type: str

---

### use-program

Run a program with the selected item's response as the argument

Default: [Empty string]

Type: str

---

### taps-command

What command to run on double taps

Default: "/palette"

Type: str

---

### theme

What color theme to use

Default: [Empty string]

Choices: "blue", "red", "green", "purple", "yellow", "grey", "contrast", "light"

Type: str

---

### tablink-effects

Effects to apply to tab text. bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "color"

Type: str

---

### bold-effects

Effects to apply to bold text. bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "bold"

Type: str

---

### italic-effects

Effects to apply to italic text. bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "italic_color"

Type: str

---

### promptlink-effects

Effects to apply to promptlinks. bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "color"

Type: str

---

### filelink-effects

Effects to apply to file links. bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "color"

Type: str

---

### commandlink-effects

Effects to apply to command links. bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "color"

Type: str

---

### highlight-effects

Effects to apply to highlight text. bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "color"

Type: str

---

### highlight-2-effects

Effects to apply to highlighted text through the Highlight action. bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "background"

Type: str

---

### quote-effects

Effects to apply to quote text. bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "color"

Type: str

---

### table-effects

Effects to apply to tables. bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "monospace"

Type: str

---

### list-effects

Effects to apply to list characters on the left. bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "color"

Type: str

---

### email-effects

Effects to apply to emails. bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "color"

Type: str

---

### url-effects

Effects to apply to URL text. bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "underline"

Type: str

---

### link-effects

Effects to apply to links. bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "underline"

Type: str

---

### path-effects

Effects to apply to path text. bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "underline"

Type: str

---

### scriptlink-effects

Effects to apply to scriptlinks. bold, italic, color, underline, monospace. Separated by _, for example: "bold_color"

Default: "color"

Type: str

---

### mouse-scroll

Scroll lists by simply focusing items with the mouse

Default: False

Action: store_true

---

### thinking-text

Text to show temporarily while the AI is thinking

Default: "Thinking..."

Type: str

---

### generating-text

Text to show temporarily while the AI is generating

Default: "Generating..."

Type: str

---

### media-dir

Where to save media

Default: [Empty string]

Type: str

---

### logs-dir

Where to save the logs

Default: [Empty string]

Type: str

---

### documents-dir

Where to save documents

Default: [Empty string]

Type: str

---

### images-dir

Where to save generated images

Default: [Empty string]

Type: str

---

### scripts-dir

Where the scripts are located

Default: [Empty string]

Type: str

---

### stash-dir

Where the stash is located

Default: [Empty string]

Type: str

---

### log-name-user

Name to use for the user name in logs

Default: [Empty string]

Type: str

---

### log-name-ai

Name to use for the AI name in logs

Default: [Empty string]

Type: str

---

### upload-name-user

Name to use for the user name on uploads

Default: [Empty string]

Type: str

---

### upload-name-ai

Name to use for the AI name on uploads

Default: [Empty string]

Type: str

---

### upload-format

Default upload format to use directly [text, json, markdown, raw]

Default: [Empty string]

Type: str

---

### upload-title

Default upload title to use directly

Default: [Empty string]

Type: str

---

### no-upload-prompts

Don't include the user prompts in the uploads

Action: store_false

---

### upload-thoughts

Include the thoughts in the uploads

Default: False

Action: store_true

---

### generic-names-logs

Show generic names in logs, like User and AI

Default: False

Action: store_true

---

### generic-names-uploads

Show generic names in uploads, like User and AI

Default: False

Action: store_true

---

### signals

Path to a file that defines the available signals.

A signals file can look like this:

{
    "test": {
        "url": "https://test.com/submit",
        "method": "POST",
        "format": "text",
        "items": "all",
        "content": "status",
        "length": 500,
        "single": true,
        "data": {
            "username": "melt",
            "key": "someAuthKey"
        }
    }
}

Default: [Empty string]

Type: str

---

### config-dir

Path for the config files

Default: [Empty string]

Type: str

---

### data-dir

Path for the data files

Default: [Empty string]

Type: str

---

### border-effect

Change the border color when streaming responses

Default: False

Action: store_true

---

### border-effect-color

The color of the border effect

Default: [Empty string]

Type: str

---

### argfile

Path to a file that overrides the arguments. It also checks ~/.config/meltdown/args.json

Default: [Empty string]

Type: str

---

### max-items

Max number of items a conversation can have

Default: 500

Type: int

---

### var

Add an input variable. Like "x = the world"

Action: append

Type: str

---

### variable-prefix

The prefix used for variables. For example $ in $name

Default: "$"

Type: str

---

### no-keep-empty-tab

Allow new tabs to be opened when the last one is empty

Action: store_false

---

### join-lines-char

The character used to join the lines

Default: "👾"

Type: str

---

### delimiter

The separator between the names and the message

Default: ":"

Type: str

---

### no-autoscroll-interrupt

Don't stop auto scroll on manual scrolling

Action: store_false

---

### test

Run a specific test

Default: [Empty string]

Type: str

---

### pin-icon

The icon to use on pinned tabs

Default: "⭐"

Type: str

---

### auto-sort-pins

Sort the pins to the start automatically

Default: False

Action: store_true

---

### image-size

The size to use for images. 1024x1024 might be the minimum

Default: "1024x1024"

Type: str

---

### image-quality

The image quality. i.e low, medium, high, or auto

Default: "auto"

Type: str

---

### image-model

The model used for image generation

Default: "gpt-image-2"

Type: str

---

### auto-title

Generate tab titles automatically

Default: False

Action: store_true

---

### title-model

The model used for title generation

Default: [Empty string]

Type: str

---

### auto-program

Run a program automatically after a response

Default: False

Action: store_true

---

### crop-user

Crop long user prompts to these characters. 0 to disable

Default: 0

Type: int

---

### explain-sample

When using the 'Explain' button on snippets, how much of the snippet should be used in the prompt

Default: 250

Type: int

---

### markdown-think-start

The text that replaces the <think> token

Default: "Thinking..."

Type: str

---

### markdown-think-end

The text that replaces the </think> token

Default: "---"

Type: str

---

### reverse-tablist

Reverse the list of tabs when shown

Default: False

Action: store_true

---

### no-current-recent-item

Don't show the current value in recent item lists like when right clicking the input

Action: store_false

---

### tooltip-delay

The delay in ms for showing the tooltips

Default: 600

Type: int

---

### notify-duration

How long notifications last

Default: 5000

Type: int

---

### minimal-info

Don't show the full info on conversation items

Default: False

Action: store_true

---

### font-family-serif

Font to use for serif

Default: "serif"

Type: str

---

### font-family-sans

Font to use for sans

Default: "sans-serif"

Type: str

---

### font-family-mono

Font to use for monospace

Default: "monospace"

Type: str

---

### melt-site

The Melt site to use for uploads

Default: "https://melt.merkoba.com"

Type: str

---

### say-user-message

Default message to use when saying something as the user

Default: "Say this"

Type: str

---

### no-start-tasks

Don't start tasks automatically

Action: store_false

---

### no-task-debounce

Don't debounce tasks when streaming

Action: store_false

---

### task-debounce-delay

The delay of the task debouncer

Default: 5

Type: int

---

### no-rich-console

Don't use the rich console

Action: store_false

---

### debug

Print extra information

Default: False

Action: store_true

---

### debug-litellm

Print litellm information

Default: False

Action: store_true

---

### locket

Add a command to use as a locket. Format is "[name] [command]"

Action: append

Type: str

---

### no-log-references

Don't add model reference numbers to AI responses in the logs

Action: store_false

---

### case-insensitive-highlights

Consider all cases when doing word highlights

Default: False

Action: store_true

---

### bound-highlights

Make highlights work with boundaries

Default: False

Action: store_true

---

### input-placeholder

Ask something to the AI

Default: "Ask something to the AI"

Type: str

---

### no-tooltip-count

Don't show the number of items on the tab tooltips

Action: store_false

---

### no-show-thinking

Don't show the thinking text when streaming

Action: store_false

---

### no-strip-thoughts

Include the thoughts as part of the conversation history

Action: store_false

---

### no-strip-thoughts-logs

Include the thoughts as part of the logs

Action: store_false

---

### no-strip-thoughts-copy

Include the thoughts when copying AI

Action: store_false

---

### strip-thoughts-views

Don't include the thoughts as part of the views

Default: False

Action: store_true

---

### no-snippet-button-explain

Don't show the Explain button in the snippets

Action: store_false

---

### no-snippet-button-shell

Don't show the Shell button in the snippets

Action: store_false

---

### no-snippet-button-python

Don't show the Python button in the snippets

Action: store_false

---

### no-clear-files-on-submit

Don't clear the files when submitting a prompt

Action: store_false

---

### no-confirm-run-shell

Run a shell command without confirmation

Action: store_false

---

### no-confirm-run-python

Run a python command without confirmation

Action: store_false

---

### no-confirm-explain

Run an explain command without confirmation

Action: store_false

---

### snippets-max-lines

Max number of lines a snippet has before overflow

Default: 16

Type: int

---

### snippets-max-lines-thoughts

Max number of lines a snippet has before overflow when they are thoughts

Default: 4

Type: int

---

### snippets-max-lines-prompt

Max number of lines a snippet has before overflow when they are prompts

Default: 4

Type: int

---

### snippets-wheel-vertical

Enable vertical scrollwheel on snippets

Default: False

Action: store_true

---

### snippets-wheel-horizontal

Enable horizontal scrollwheel on snippets

Default: False

Action: store_true

---

### no-recent-file-add

Don't add to the file field when using Recent, replace it entirely instead

Action: store_false

---

### no-drop-file-add

Don't add to the file field when dropping a file, replace it entirely instead

Action: store_false

---

### no-drag-and-drop

Disable drag and drop and the need for tkinterdnd2

Action: store_false

---

### locket-prompt

The instruction prompt for the lockets

Default: "You are answering on behalf of a user who has sensitive data visible only to you. Do not print, list, or summarize the raw data. Answer the user's specific question using the data, but treat the raw values as invisible to anyone reading the screen. Be direct and helpful, but never produce a dump. Use the same language as the provided text, not necessarily english."

Type: str

---

### no-browse-file-add

Replace the file field when picking a file instead of adding it

Action: store_false

---

### load-tab-debouncer

The delay for the debouncer to load the tabs

Default: 250

Type: int

---

### no-clear-intro

Don't clear the intro on the first prompt

Action: store_false

---

### max-output-width

Limit the width of the output

Default: 0

Type: int

---

### submit-on-write

Submit the prompt when Ok is pressed on the Write dialog

Default: False

Action: store_true

---

### no-spellcheck-input

Don't use spellchecking on the input

Action: store_false

---

### no-spellcheck-write

Don't use spellchecking on the Write dialog

Action: store_false

---

### no-spellcheck-other

Don't use spellchecking on other dialogs

Action: store_false

---

### full-input-context

Show items in the input context

Default: False

Action: store_true

---

### max-tool-iterations

Max number of tool use iterations before it gets stopped

Default: 20

Type: int

---

### model-in-input

Include the model name in the input's placeholder

Default: False

Action: store_true

---

### auto-close-tabs

Auto close tabs when the tab limit is reached

Default: False

Action: store_true

---

### theme-effect-color

Override the theme for the color used in text highlights

Default: [Empty string]

Type: str

---

### theme-user-color

Override the theme for the color used for the user

Default: [Empty string]

Type: str

---

### theme-ai-color

Override the theme for the color used for the ai

Default: [Empty string]

Type: str

---

### theme-background

Override the theme for the color used for the output background

Default: [Empty string]

Type: str

---

### theme-foreground

Override the theme for the color used for the output foreground

Default: [Empty string]

Type: str

---

### confirm-files-prompt

Need to confirm when submitting a prompt with files

Default: False

Action: store_true

---

### max-prompt-length

Need to confirm when submitting a prompt longer than this

Default: 2000

Type: int

---

### stream-timeout

How long to wait for streams to respond before closing them

Default: 300

Type: int

---

### tools-timeout

How long to wait for tools to respond before closing them

Default: 120

Type: int

---

### highlight-threshold

How much pixels to drag before highlighting starts

Default: 3

Type: int

---

### highlight-protection

How many seconds to block highlight after menus or dialogs close

Default: 1

Type: int

---

### no-auto-last-model

Disable changing to the last model used in the tab automatically

Action: store_false

---

### bottom-magnet

Auto drop when close to the bottom

Default: False

Action: store_true

---

### bottom-magnet-lines

How many lines is the threshold for the bottom magnet

Default: 2

Type: int

---

### no-submit-just-files

Don't submit when there is no text in the input but there are files

Action: store_false

---

### model-fallbacks

Enable model fallbacks using all configured models via litellm

Default: False

Action: store_true

---

### model-as-name

Use the model name as the name for the AI

Default: False

Action: store_true

---

### back-delay

How long to wait for consecutive back actions before resetting the back index (ms)

Default: 5000

Type: int

---

### no-link-documents

Don't print the document path when the documents are created

Action: store_false

---

### no-link-images

Don't print the image path when images are created

Action: store_false

---

### no-clear-model-picker

Don't clear the picked models after sending a prompt

Action: store_false

---

### no-thought-snippets

Don't enclose the thoughts in snippets

Action: store_false

---

### no-prompt-snippets

Don't enclose user prompts in a snippet

Action: store_false

---

### prompt-snippets-lines

Minimum number of lines to wrap prompt in a snippet

Default: 5

Type: int

---

### prompt-snippets-chars

Minimum number of characters to wrap prompt in a snippet

Default: 1000

Type: int

---

### tables-wheel-horizontal

Allow horizontal wheel on tables

Default: False

Action: store_true

---

### tables-wheel-vertical

Allow vertical wheel on tables

Default: False

Action: store_true

---

### terminal

Which terminal to prefer when running commands

Default: [Empty string]

Type: str

---

### tables-max-lines

Max number of lines the tables have

Default: 11

Type: int

---

### no-snippet-headers

Don't show the top header on snippets

Action: store_false

---

### no-table-headers

Don't show the top header on tables

Action: store_false

---

### no-submit-on-enter

Don't submit on Enter, use Ctrl+Enter instead

Action: store_false

---

### no-write-prompt-on-newline

Don't show the Write dialog when doing newlines in the input

Action: store_false

---

### write-prompt-sync

Update input box with the write dialog content on close

Default: False

Action: store_true

---

### new-tab-model

Force this model when making a new tab

Default: [Empty string]

Type: str

---

### auto-autoscroll

Start autoscrolling automatically on responses

Default: False

Action: store_true

---

### auto-autoscroll-delay

Start auto autoscroll after these ms

Default: 3000

Type: int

---

### search-limit-1

Remove the web search tool after this many iterations

Default: 1

Type: int

---

### search-limit-2

Remove the all search tools after this many iterations

Default: 2

Type: int

---

### output-padding

The padding above and below the output

Default: 10

Type: int

---

### scrollbar-hover-area

Valid wheel scroll area for the snippets and tables

Default: 50

Type: int

---

### fixer-model

The model responsible for spelling and grammar fixes

Default: [Empty string]

Type: str

---

### no-show-uselinks

Don't show the uselinks in the intro

Action: store_false

---

### no-keep-uselinks

Don't keep the uselinks after the intro is removed

Action: store_false

---

### max-tab-name

The maximum length of a tab name

Default: 70

Type: int

---

### spellcheck-min-length

The minimum length of a word for spellcheck

Default: 5

Type: int

---

### deselect-on-input-click

Deselect the output when clicking on the input

Default: False

Action: store_true

---

### stream-retries

The number of retries for streaming

Default: 3

Type: int

---

### scroller-amount

The amount of pixels to scroll when using the scroller buttons

Default: 30

Type: int

---

### list-sort

Control the sort order of files in list commands (asc or desc)

Default: "desc"

Choices: "asc", "desc"

Type: str

---

### tables-wheel-vertical-amount

The amount of pixels to scroll when using the vertical wheel on tables

Default: 1

Type: int

---

### tables-wheel-horizontal-amount

The amount of pixels to scroll when using the horizontal wheel on tables

Default: 1

Type: int

---

### snippets-wheel-vertical-amount

The amount of pixels to scroll when using the vertical wheel on snippets

Default: 1

Type: int

---

### snippets-wheel-horizontal-amount

The amount of pixels to scroll when using the horizontal wheel on snippets

Default: 1

Type: int

---

### open-log

Open the log file after creation

Default: False

Action: store_true

---

### hard-autoscroll

Make autoscroll persistent by default

Default: False

Action: store_true

---

### no-show-files

Don't show the used files in the prompts

Action: store_false

---

### no-format-streaming

Don't format the streaming output

Action: store_false

---

### no-auto-portrait

Disable automatic portrait mode

Action: store_false

---

### auto-portrait-delay

The delay for automatic portrait mode

Default: 3000

Type: int

---

### section-start

The start tag to define fragment and character item names

Default: "[["

Type: str

---

### section-end

The end tag to define fragment and character item names

Default: "]]"

Type: str

---

### fragment-start

The start tag when using fragments in System, Characters, or the input

Default: "{{"

Type: str

---

### fragment-end

The end tag when using fragments in System, Characters, or the input

Default: "}}"

Type: str

---

### no-expand-fragments-prompt

Do not expand prompt fragments in the displayed prompt

Action: store_false

---

### expand-fragments-recent

Expand prompt fragments in recent prompt items

Default: False

Action: store_true
