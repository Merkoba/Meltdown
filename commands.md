# Commands

Commands can be chained:

```
/tab 2 & /sleep 0.5 & /select
```

This will select tab 2, then wait 500ms, then select all.

Here are all the available commands:

---

### clear

Clear all conversation messages from the current tab

Use 'force' to force

---

### clearinput

Clear the user input box and remove any attached files

Use 'force' to force

---

### exit

Exit the application completely

Optional delay in seconds

---

### like

Send positive feedback (like) for the AI's most recent response

---

### dislike

Send negative feedback (dislike) for the AI's most recent response

---

### cancelexit

Cancel a pending application exit if a delay was specified

---

### compact

Toggle compact UI mode to reduce vertical spacing between items

---

### log

Open the log menu to view or export conversation history

---

### logtext

Save the current conversation history to a raw text file

---

### logtext2

Save the current conversation history to a raw text file, toggling AI thoughts visibility

---

### logjson

Save the current conversation history to a JSON structured file

---

### logjson2

Save the current conversation history to a JSON file, toggling AI thoughts visibility

---

### logmarkdown

Save the current conversation history to a formatted Markdown file

---

### logmarkdown2

Save the current conversation history to a Markdown file, toggling AI thoughts visibility

---

### logtextall

Save all open conversations across all tabs to individual text files

---

### logtextall2

Save all open conversations to individual text files, toggling AI thoughts visibility

---

### logjsonall

Save all open conversations across all tabs to individual JSON files

---

### logjsonall2

Save all open conversations to individual JSON files, toggling AI thoughts visibility

---

### logmarkdownall

Save all open conversations across all tabs to individual Markdown files

---

### logmarkdownall2

Save all open conversations to individual Markdown files, toggling AI thoughts visibility

---

### resize

Resize the application window (e.g., provide dimensions like '800x600')

---

### stop

Immediately interrupt and stop the current AI response stream

---

### top

Scroll the conversation view completely to the top

---

### bottom

Scroll the conversation view completely to the bottom

---

### maximize

Toggle maximizing the application window to fill the screen

---

### close

Close the currently active conversation tab

Use 'force' to force

---

### closeothers

Close all conversation tabs except the currently active one

Use 'force' to force

---

### closeall

Close all currently open conversation tabs

Use 'force' to force

---

### closeold

Close tabs that have been inactive for a while

Use 'force' to force

---

### closeoldest

Close the oldest active conversation tab

Use 'force' to force

---

### closeempty

Close all tabs that have no conversation history

Use 'force' to force

---

### closepins

Close all conversation tabs that are currently pinned

Use 'force' to force

---

### closenormal

Close all normal (unpinned) conversation tabs

Use 'force' to force

---

### closeleft

Close all tabs located to the left of the currently active tab

Use 'force' to force

---

### closeright

Close all tabs located to the right of the currently active tab

Use 'force' to force

---

### closepicked

Open a menu to pick specific conversation tabs to close

Use 'force' to force

---

### closehalf

Close the first half of all open conversation tabs

Use 'force' to force

---

### refresh

Refresh and redraw the current conversation tab UI

---

### replay

Replay the conversation history one message at a time (useful for debugging)

---

### stream

Simulate streaming the conversation history for debugging. Accepts a seed to get predictable results

---

### new

Open a new, empty conversation tab. Optionally provide a name

---

### newstart

Open a new conversation tab at the beginning of the tab list

---

### about

Show the 'About' dialog with application information

---

### help

Show the general help overview dialog

You can filter by text

---

### commands

Show the documentation dialog listing all available commands

You can filter by text

---

### arguments

Show the documentation dialog detailing command line arguments

You can filter by text

---

### scripts

Show the documentation dialog detailing script functions

You can filter by text

---

### running

List all running scripts and their tab IDs

---

### scriptsmenu

Open the scripts menu to show a list of available and running scripts

---

### stopscripts

Stop all running scripts

---

### stopscript

Stop a specific script by providing its tab ID

---

### keyboard

Show the documentation dialog for keyboard shortcuts

You can filter by text

---

### list

Display a searchable list of all open tabs to quickly navigate

---

### find

Search for a specific text string within the current tab

---

### findall

Search for a specific text string across all open tabs

---

### findallprev

Search backwards for a text string across all open tabs

---

### first

Navigate to the first tab in the tab bar

---

### last

Navigate to the last tab in the tab bar

---

### middle

Navigate to the tab situated in the middle of the tab bar

---

### config

Open the configuration menu, or view/set/reset specific config values

---

### session

Open the session management menu

---

### reset

Reset all configuration settings to their default values

Use 'force' to force

---

### copytext

Copy the current conversation formatted as raw text to the clipboard

---

### copyjson

Copy the current conversation formatted as JSON to the clipboard

---

### copymarkdown

Copy the current conversation formatted as Markdown to the clipboard

---

### viewtext

View the current conversation formatted as raw text

---

### viewjson

View the current conversation formatted as JSON

---

### viewmarkdown

View the current conversation formatted as Markdown

---

### move

Move the current tab to the start or end of the tab bar

---

### tab

Navigate directly to a tab by providing its exact number or name

---

### fullscreen

Toggle full-screen mode for the application

---

### findprev

Navigate to the previous occurrence of the active search match

---

### findnext

Navigate to the next occurrence of the active search match

---

### scrollup

Scroll the conversation view upwards

---

### scrollupmore

Scroll the conversation view upwards by a larger amount

---

### scrolldown

Scroll the conversation view downwards

---

### scrolldownmore

Scroll the conversation view downwards by a larger amount

---

### context

Open the context management list for the current tab

---

### left

Navigate to the tab immediately to the left

---

### right

Navigate to the tab immediately to the right

---

### moveleft

Shift the position of the current tab one spot to the left

---

### moveright

Shift the position of the current tab one spot to the right

---

### movestart

Move the current tab to the very beginning of the tab bar

---

### moveend

Move the current tab to the very end of the tab bar

---

### main

Show the main application menu

---

### savesession

Save the current state of all tabs as a session file

You can provide a file name. You can use 'last'

---

### loadsession

Load a previously saved session file, restoring its tabs

You can provide a file name. You can use 'last'

---

### saveconfig

Save the current configuration settings to a specific file

You can provide a file name. You can use 'last'

---

### loadconfig

Load configuration settings from a specific file

You can provide a file name. You can use 'last'

---

### copyall

Copy all text from the current conversation tab to the clipboard

---

### selectall

Highlight and select all text in the current tab

---

### deselect

Clear any text selection in the current tab

---

### models

Open the model selection and management menu

---

### addmodel

Add a new AI model configuration

---

### recent

Show a menu of recently used AI models

---

### files

Open the file attachment management interface

---

### browse

Open a file browser to select files to attach

---

### usetab

Attach the contents of the current tab as context for the prompt

---

### picktab

Open a menu to pick another tab to attach as context

---

### palette

Open the command palette to search and execute commands

---

### rename

Rename the current tab. Optionally provide the new name as an argument

---

### prompt

Open a new tab and immediately submit the provided prompt

---

### promptforce

Open a new tab and force submission of the prompt, bypassing checks

---

### write

Fill the input box with the specified text prompt without submitting

---

### writemax

Fill the input box with the specified text and maximize the window

---

### type

Directly set the input box content to the exact specified text

---

### sleep

Pause command execution for a specified number of seconds

---

### hide

Close all active dialogs, menus, and popups

---

### printconfig

Print all active configuration settings to the conversation

---

### bigger

Increase the application font size

---

### smaller

Decrease the application font size

---

### font

Set the application font size to a specific value

---

### fontfamily

Set the application font family to a specific font name

---

### resetfont

Reset the font size and family to their default values

---

### togglescroll

Toggle between scrolling to the top and bottom of the view

---

### stats

Show internal application statistics and diagnostic info

---

### memory

Show current memory usage statistics for the application

---

### started

Show the total uptime since the application started

---

### sticky

Toggle window always-on-top (sticky) mode

---

### commandoc

Generate a markdown file documenting all available commands

---

### argumentdoc

Generate a markdown file documenting all command-line arguments

---

### keyboardoc

Generate a markdown file documenting all keyboard shortcuts

---

### active

Navigate to the tab that is currently actively streaming a response

---

### system

Open the editor to modify the current system prompt

---

### fragments

Open the editor to modify prompt fragments

---

### more

Open the 'More' supplementary actions menu

---

### tabmenu

Open the context menu for managing the current tab

---

### fontmenu

Open the font customization menu

---

### llamacpp

Open the settings menu for the Llama.cpp integration

---

### openai

Open the settings menu for the OpenAI provider

---

### google

Open the settings menu for the Google Gemini provider

---

### anthropic

Open the settings menu for the Anthropic provider

---

### moonshot

Open the settings menu for the Moonshot provider

---

### openrouter

Open the settings menu for the OpenRouter provider

---

### openaikey

Prompt to securely set the OpenAI API key

---

### googlekey

Prompt to securely set the Google Gemini API key

---

### anthropickey

Prompt to securely set the Anthropic API key

---

### moonshotkey

Prompt to securely set the Moonshot API key

---

### openrouterkey

Prompt to securely set the OpenRouter API key

---

### opentext

Open the current conversation in an external text editor

---

### openjson

Open the current conversation JSON in an external editor

---

### openmarkdown

Open the current conversation Markdown in an external editor

---

### usetext

Use the current conversation text as input context

---

### usejson

Use the current conversation JSON as input context

---

### usemarkdown

Use the current conversation Markdown as input context

---

### submit

Submit the current text in the input box as a prompt

---

### fresh

Submit a prompt starting a fresh context, ignoring conversation history

---

### model

Immediately switch the active AI model by providing its name

---

### toggletabs

Toggle the visibility of the tab bar interface

---

### summarize

Generate an AI summary of the current conversation history

---

### delete

Delete a specific message item from the conversation by its number

You can use a specific number, or words like 'first' and 'last'

---

### deleteabove

Delete all message items above a specified message number

You can use a specific number, or words like 'first' and 'last'

---

### deletebelow

Delete all message items below a specified message number

You can use a specific number, or words like 'first' and 'last'

---

### deleteothers

Delete all message items except the specified message number

You can use a specific number, or words like 'first' and 'last'

---

### date

Show a popup displaying the current system date and time

---

### explain

Ask the AI to explain the currently selected text

---

### newexplain

Open a new tab and ask the AI to explain the currently selected text

---

### search

Perform a web search using the currently selected text

---

### copy

Copy both the user prompt and AI response from the last exchange

---

### copyuser

Copy only the user prompt from the last exchange

---

### copyai

Copy only the AI response from the last exchange

---

### copythoughts

Copy the AI's internal reasoning/thoughts from the last response

---

### args

Display the command-line arguments used to launch the application

---

### prev

Navigate back to the previously focused tab

---

### nothing

Perform a no-op (does nothing, used for placeholder bindings)

---

### random

Populate the input box with a randomly generated creative prompt

---

### toggleframe

Toggle the visibility of a specific UI frame element by name

---

### showframe

Force show a specific UI frame element by name

---

### hideframe

Force hide a specific UI frame element by name

---

### lastlog

Open the most recently saved log file in a new tab

---

### autoscroll

Toggle the automatic scrolling behavior for new incoming text

Optional up or down argument

---

### autoscrollup

Toggle automatic scrolling upwards instead of downwards

---

### startautoscroll

Force start the automatic scrolling behavior

Optional up or down argument

---

### autoscrollhard

Auto scroll in persistent mode so it keeps being active

Optional up or down argument

---

### autoscrollstop

Force stop the automatic scrolling behavior

---

### faster

Increase the speed of the automatic scrolling behavior

---

### slower

Decrease the speed of the automatic scrolling behavior

---

### repeat

Re-submit a past prompt, maintaining the history up to that point

---

### repeatclean

Re-submit a past prompt, but start with a clean, empty history

---

### repeatfull

Re-submit a past prompt, including all history up to the present

---

### copyitem

Copy the entire contents of a specified past message item

---

### selectitem

Highlight and select the text of a specified past message item

---

### use

Insert the text of a specified past message item into the input box

---

### info

Display detailed metadata and information about a specific message item

---

### profile

Open the user profile configuration menu

---

### portrait

Display the visual portrait associated with the active AI persona

---

### describe

Request the AI to visually describe the current state or an image

---

### theme

Open the theme selection menu to change application colors

---

### size

Display character counts and length metrics for the current tab

---

### information

Show a general information dialog about the current context

---

### upload

Open the upload menu to send the conversation to Melt. Optional 'all' or 'last' argument

---

### uploadfull

Start a full comprehensive upload process for the conversation. Optional 'all' or 'last' argument

---

### uploadmarkdown

Upload the conversation formatted as Markdown to a hosting service. Optional 'all' or 'last' argument

---

### uploadraw

Upload the raw conversation data to a hosting service. Optional 'all' or 'last' argument

---

### uploadjson

Upload the conversation formatted as JSON to a hosting service. Optional 'all' or 'last' argument

---

### uploadtext

Upload the conversation formatted as plain text to a hosting service. Optional 'all' or 'last' argument

---

### count

Count and display the total number of open tabs and message items

---

### signal

Trigger a specific internal application signal by its identifier name

---

### arg

Set or override a command-line argument during application runtime

---

### setvar

Set a custom variable (e.g., `/setvar x 10` sets `$x` to 10)

---

### unsetvar

Remove a previously set custom variable

---

### readvar

Display the current value of a specific custom variable

---

### vars

Display a list of all currently set custom variables and their values

---

### print

Print a message to the application display with markdown formatting

---

### rawprint

Print a raw text message to the application display without formatting

---

### pin

Pin the current tab to prevent it from being easily closed

---

### unpin

Unpin the current tab, allowing normal closure

---

### togglepin

Toggle the pinned status of the current tab

---

### pins

Show a filtered list displaying only currently pinned tabs

---

### sortpins

Reorder the tab bar to place all pinned tabs at the beginning

---

### sortpinsend

Reorder the tab bar to place all pinned tabs at the end

---

### image

Generate an image using the AI based on the provided prompt string

---

### setalias

Create a command alias (e.g., `/setalias mycmd /clearinput`)

---

### unsetalias

Remove a previously created command alias

---

### readalias

Display the target command sequence for a specific alias

---

### say

Output the provided text exactly as it is, without processing

---

### program

Execute an external program, passing the last AI response as input

---

### notify

Trigger a system desktop notification displaying a custom message

---

### filter

Filter the visible conversation items by matching specific text

---

### randomconfig

Randomize a subset of non-critical configuration settings for fun

---

### enabletasks

Enable the execution of scheduled or background automatic tasks

---

### disabletasks

Disable the execution of scheduled or background automatic tasks

---

### snippets

Print the total count of loaded code or text snippets

---

### locket

Query or retrieve information from a saved memory locket

---

### next

Queue a prompt to be executed automatically after the current one finishes

---

### itemup

Scroll the view to focus on the message item immediately above

---

### itemdown

Scroll the view to focus on the message item immediately below

---

### metacmds

Request the AI to analyze and explain the available system commands

---

### metargs

Request the AI to analyze and explain the available command arguments

---

### alltools

Enable all available AI agent tools globally

---

### notools

Disable all available AI agent tools globally

---

### enablesearchtool

Enable the web search tool for the AI agent

---

### disablesearchtool

Disable the web search tool for the AI agent

---

### togglesearchtool

Toggle the enabled state of the web search tool

---

### enableimagetool

Enable the image generation tool for the AI agent

---

### disableimagetool

Disable the image generation tool for the AI agent

---

### toggleimagetool

Toggle the enabled state of the image generation tool

---

### enablememorytool

Enable the long-term memory locket tool for the AI agent

---

### disablememorytool

Disable the long-term memory locket tool for the AI agent

---

### togglememorytool

Toggle the enabled state of the long-term memory locket tool

---

### enabledocumenttool

Enable the document reading and parsing tool for the AI agent

---

### disabledocumenttool

Disable the document reading and parsing tool for the AI agent

---

### toggledocumenttool

Toggle the enabled state of the document reading tool

---

### showsystem

Display the fully rendered system prompt currently driving the AI

---

### lastmodel

Switch the active model back to the previously used model in this tab

---

### back

Navigate back to the tab that was active before the current one

---

### fork

Create a new tab referencing the current one and execute a new prompt

---

### forkfirst

Create a new tab referencing the first message and execute a prompt

---

### forklast

Create a new tab referencing the last message and execute a prompt

---

### script

Execute a registered Python script by providing its filename

---

### openscript

Open a registered Python script file in the editor to view its code

---

### makescript

Generate a new Python script to automate in-app tasks based on a prompt

---

### listscripts

List all available script files

---

### listimages

List all available image files

---

### listdocuments

List all available document files

---

### liststash

List all available stash files

---

### listlogs

List all available log files

---

### listconfigs

List all available configuration files

---

### listsessions

List all available session files

---

### pdf

Make a PDF document of the current conversation and save it to the documents folder

You can provide a file name. You can use 'last'

---

### showportrait

Show the portrait of the character in the corner

---

### lastportrait

Show the portrait of the character from the last message
