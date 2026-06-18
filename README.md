## An interface to AI

Meltdown is a desktop application for chatting with large language models.

It offers hundreds of arguments and commands, with plenty of features for power users.

Written entirely in **Python** using **Tkinter** for the GUI, it is built first and foremost as a conversational tool rather than a coding assistant.

It does not try to do everything AI-related; instead, it focuses on doing a few things very well.

Tkinter's limitations encourage an unconventional design, requiring custom widgets and creative solutions to everyday interface problems. The result is a utilitarian interface that lets you view and manipulate text in many different ways.

**Meltdown** is named after the album by *Vinnie Moore*.

---

## Index

1. [Installation](#installation)
1. [Local Models](#localmodels)
1. [ChatGPT](#chatgpt)
1. [Gemini](#gemini)
1. [Claude](#claude)
1. [Kimi](#kimi)
1. [OpenRouter](#openrouter)
1. [Paths](#paths)
1. [Profiles](#profiles)
1. [Input](#input)
1. [Commands](#commands)
1. [Tabs](#tabs)
1. [Markdown](#markdown)
1. [Snippets](#snippets)
1. [Find](#find)
1. [Image Generation](#image-generation)
1. [Console](#console)
1. [Listener](#listener)
1. [Logs](#logs)
1. [Upload](#upload)
1. [Signals](#signals)
1. [Aliases](#aliases)
1. [Triggers](#triggers)
1. [Tasks](#tasks)
1. [Config](#set)
1. [Args](#args)
1. [Argfile](#argfile)
1. [Loading](#loading)
1. [Custom Prompts](#custom)
1. [Palette](#palette)
1. [Double Taps](#taps)
1. [Gestures](#gestures)
1. [Variables](#variables)
1. [Files](#files)
1. [Themes](#themes)
1. [Compact](#compact)
1. [Autoscroll](#autoscroll)
1. [Join Lines](#join)
1. [Pins](#pins)
1. [Lockets](#lockets)
1. [Repeat](#repeat)
1. [Keywords](#keywords)
1. [Tips](#tips)
1. [Search](#search)
1. [Memory](#memory)
1. [Next](#next)
1. [Up & Down](#updown)
1. [Thinking](#thinking)
1. [Tool Calling](#toolcalling)
1. [Spellcheck](#spellcheck)
1. [Meta](#meta)
1. [Fragments](#fragments)
1. [Drag and Drop](#dragdrop)
1. [Summarize](#summarize)
1. [Concurrency](#concurrency)
1. [Models](#models)
1. [Documents](#documents)
1. [Top Buttons](#topbuttons)
1. [Tables](#tables)
1. [Languages](#languages)
1. [Select Next](#selectnext)
1. [Model Fallbacks](#modelfallbacks)
1. [Model Names](#modelnames)
1. [Back Button](#backbutton)
1. [Auto Title](#autotitle)
1. [Clipboard](#clipboard)
1. [Scripts](#scripts)
1. [Smart Scrolling](#smartscrolling)

### Docs

1. [Commands](commands.md)
1. [Arguments](arguments.md)
1. [Keyboard](keyboard.md)
1. [Scripts](scripts.md)

---

## Installation <a name="installation"></a>

> This application has only been tested on **Linux**.

---

### Using pipx

The easiest way to install Meltdown is with [pipx](https://pypi.org/project/pipx/):

```sh
pipx install git+https://github.com/Merkoba/Meltdown
```

To upgrade:

```sh
pipx upgrade meltdown
```

After installation, the `meltdown` command will be available. On Linux, a `.desktop` entry is also created so you can launch it from your applications menu.

To uninstall:

```sh
pipx uninstall meltdown
```

---

### Manual Installation

For a manual install, create a virtual environment and use `requirements.txt`. The included `scripts/venv.sh` automates this step.

Launch the program with `./run.sh` from the project root.

---

### Using the Flake

Try it without installing:

```sh
nix run
```

Install it:

```sh
nix profile install
```

Or add it to your system configuration.

---

## Local Models <a name="localmodels"></a>

Meltdown can connect to any openai-compatible server.

That can be a `llama.cpp` running on your machine or in the network.

You can use something like: `http://localhost:9174::Meta-Llama-3.1-8B-Instruct-Q5_K_M` for the model (omit the extension).

If the server requires an API key it will prompt you so you can add it.

---

## ChatGPT <a name="chatgpt"></a>

OpenAI's ChatGPT is supported.

Set your API key through the model menu or with the `/openaikey` command, then select a model from the menu or type its name directly.

---

## Gemini <a name="gemini"></a>

Google's Gemini is supported.

Set your API key through the model menu or with the `/googlekey` command, then select a model.

---

## Claude <a name="claude"></a>

Anthropic's Claude is supported.

Set your API key through the model menu or with the `/anthropickey` command, then select a model.

---

## Kimi <a name="kimi"></a>

Moonshot's Kimi is supported.

Set your API key through the model menu or with the `/moonshotkey` command, then select a model.

---

## OpenRouter <a name="openrouter"></a>

OpenRouter models are supported.

Set your API key through the model menu or with the `/openrouterkey` command, then select a model.

Use the format: `openrouter/openai/gpt-latest`

That is: openrouter/provider/model

## Paths <a name="paths"></a>

Most files are stored in the system's data directory (`~/.local/share` on Linux). Configuration files live in the system's config directory (`~/.config` on Linux).

Full paths include the program name and current profile. For a profile named `dev`:

- **Data:** `~/.local/share/meltdown/dev`
- **Config:** `~/.config/meltdown/dev`

In general, the `config` directory is safe to back up and contains minimal personal information. The `data` directory contains conversations, input history, and API keys, so treat it as private.

You can override these paths with `--data-dir` and `--config-dir`.

---

## Profiles <a name="profiles"></a>

Meltdown supports multiple isolated profiles. The default profile is `main`.

Each profile has its own configuration and data. Launch with a different profile using `--profile`:

```sh
meltdown --profile dev
```

To open the directories for the current profile, use the `/profile` command.

---

## Input <a name="input"></a>

The input box at the bottom is where you type messages. Press **Enter** to send.

- Press **Up** / **Down** to cycle through previous inputs.
- Right-click the input to see recently used entries.
- Click **Write** to open a larger popup for long prompts (submit with **Ctrl + Enter** or the button).
- Prefix your input with `/` to run a command instead of chatting.

The **System Prompt** can be edited from the main menu or with `/system`. It defines the rules that guide the AI's behavior.

---

## Commands <a name="commands"></a>

Meltdown provides many commands for performing actions. Type them directly into the input, e.g. `/logtext`.

Some commands accept arguments: `/find fun`.

Press **Tab** to autocomplete commands; press it again to cycle through similar matches. Commands also use fuzzy similarity matching, so slight typos will still match the intended command.

---

## Tabs <a name="tabs"></a>

Each conversation lives in its own tab on a horizontal tab bar.

**Opening tabs:**
- Click the **New** button
- Type `/new`
- Double-click an empty area of the tab bar
- Press **Ctrl + T** or **Ctrl + N**

**Closing tabs:**

![](img/close.png)

There is a configurable maximum number of open tabs (default: **100**). Once the limit is reached, you must close old tabs before opening new ones. It is best not to set this limit too high; the recommended workflow is to close all tabs periodically or use **Close Old**.

**Navigation shortcuts:**
- Scroll the mouse wheel over the tab bar to cycle through tabs.
- **Shift + wheel** over the conversation text also cycles tabs.
- **Ctrl + wheel** on the tab bar reorders tabs left or right.
- **Shift + wheel** on the tab bar scrolls the tab bar without changing tabs.

**Other tab features:**
- Right-click a tab or use `/list` to open a filterable tab list.
- New tabs receive a short random name. After the first AI response, the name is updated automatically. Rename a tab via right-click or `/rename`.
- Drag tabs to reorder them.
- **Shift**-click or **Ctrl**-click to select multiple tabs for batch moves or closes.
- Middle-click a tab to close it. Empty tabs close without confirmation (configurable).
- When only one tab exists, the tab bar hides automatically. It appears as soon as a second tab is created. You can change this behavior to always or never show the tab bar.

By default, if the last tab is empty, creating a new tab will focus it instead of spawning another. Use `--no-keep-empty-tab` to disable this.

---

## Markdown <a name="markdown"></a>

Meltdown includes a custom-built Markdown parser—no external library required. It handles the most common elements: bold, italic, quotes, inline code, headers, horizontal rules, and snippets.

Formatting is applied efficiently, updating only the last line when streaming text. Each Markdown element can be enabled or disabled independently for **user** and **AI** messages via arguments.

---

## Snippets <a name="snippets"></a>

Triple backticks produce code snippets with automatic syntax highlighting powered by **Pygments**:

![](img/snippets.png)

Each snippet has action buttons on the top right:

- **Use** — saves the snippet to the `$snippet` variable for later use in the input.
- **Explain** — asks the AI to explain the snippet.
- **Shell** — Run the code in the shell.
- **Python** — Run the code with python.
- **Find** — searches for text inside the snippet.
- **Select** — selects all text in the snippet.
- **Copy** — copies all text in the snippet.

---

## Find <a name="find"></a>

The find widget searches for text within the current conversation. Open it with **Ctrl + F**, **F3**, `/find`, or through the **More** menu.

- Match partial or whole words.
- Toggle case-sensitive or case-insensitive search.
- Press **Shift + Enter**, **Shift + F3**, or middle-click the buttons to search in reverse.

To search across **all** conversations, use `/findall`.

![](img/find.png)

---

## Image Generation <a name="image-generation"></a>

Meltdown can generate images using models such as `gpt-image-2`. Set the image model via `--image-model model-name`.

Use the `/image` command:

```text
/image powerhouse of the cell
```

Some chat models (like `gpt-4o`) also support conversational image generation via tools—simply ask the model to create an image.

Various aspects of image generation can be customized through arguments.

---

## Console <a name="console"></a>

Enable the external console with `--console`. This lets you send prompts or commands to the running Meltdown instance from the terminal that launched it.

The console uses `prompt_toolkit` and offers autocomplete suggestions based on recent words and available commands. It is ideal for dual-monitor setups where Meltdown runs on one screen and a terminal controls it on another.

The console is disabled by default because it can cause issues (such as high CPU usage) in certain launch environments, but it works well when started from a normal terminal.

![](img/console.jpg)

![](img/console_2.jpg)

---

## Listener <a name="listener"></a>

Enable file-based remote control with `--listen`. Meltdown watches a file for changes using `watchdog`. When text appears, it is used as a prompt (or command, if prefixed with the command prefix). The file is then emptied.

By default on Linux, the file is `/tmp/mlt_meltdown.input`. You can override this with `--listen-file`.

Example:

```sh
echo "hello" > /tmp/mlt_meltdown.input
echo "/new" > /tmp/mlt_meltdown.input
```

---

## Logs <a name="logs"></a>

Conversations can be saved to disk in **text**, **JSON**, or **Markdown** format.

Save the current conversation via right-click, or use `/log`, `/logtext`, `/logjson`, and `/logmarkdown`. There are also commands to save all open tabs at once.

By default, logs are stored in the data directory; this is configurable. After saving, a notification lets you open the file directly.

Use variations such as `/logtext2` to toggle the inclusion of the AI's thought process.

---

## Upload <a name="upload"></a>

Conversations can be uploaded to text hosting services.

Current services are:

- melt (default, it should work without configuration)

- rentry (should work without configuration)

- harambe (needs account info to work)

Check the args for all the upload-related arguments.

After uploading, a message appears with the URL and password for easy copying. Both are also printed in the conversation window.

You can upload the entire conversation or just the last message.

![](img/upload.jpg)

---

## Signals <a name="signals"></a>

Signals allow you to send conversation data to remote servers via HTTP requests.

Create a JSON file and point to it with `--signals ~/signals.json`.

Example configuration:

```json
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
```

### Options

| Key | Description | Default |
|-----|-------------|---------|
| `url` | Target URL (required) | — |
| `method` | `POST`, `GET`, or `PUT` | `POST` |
| `format` | `text`, `json`, or `markdown` | `json` |
| `items` | `all` (full conversation) or `last` (final item only) | `all` |
| `content` | JSON key for the conversation text (required) | — |
| `length` | Maximum character limit (`0` = unlimited) | `0` |
| `single` | Send content as a single line | `false` |
| `data` | Additional keys to include in the request | `{}` |

The `data` object supports keywords such as `((now))` (Unix timestamp) and `((date))` (full date).

Run a signal with `/signal test`. Feedback appears in the window on success or failure.

---

## Aliases <a name="aliases"></a>

Create command aliases and chain multiple commands together.

```text
--alias test="/top & /sleep 0.5 & /about"
```

Now `/test` runs `/top`, waits 500 ms, then runs `/about`.

Aliases are useful for quickly switching model configurations:

```text
--alias mini="/config model gpt-4o-mini & /config temperature 0.1"
```

---

## Triggers <a name="triggers"></a>

Triggers expand a short phrase into a longer prompt upon submission.

```text
--trigger "the thing = Come up with a new theory about The Thing"
```

Typing exactly `the thing` and pressing Enter will submit the full text instead.

Another handy trigger:

```text
--trigger "... = Please continue talking"
```

---

## Tasks <a name="tasks"></a>

Register periodic tasks that run automatically.

Format: `[interval] [commands] [/now]`

```text
--task "60 /signal update"
```

This runs `/signal update` every 60 seconds.

Add `/now` to run the task immediately on startup:

```text
--task "60 /signal update /now"
```

Units are supported: `s` (seconds), `m` (minutes), `h` (hours), `d` (days).

```text
--task "2h /prompt tell me something about ((noun))"
```

---

## Changing Config <a name="set"></a>

The `/config` command changes any widget's value in real time.

```text
/config model gemini-1.5
/config name_user Bob
```

Hover over a widget to see its internal name.

---

## Changing Arguments <a name="args"></a>

Most arguments are set at launch, but many can be changed while the program is running with the `/arg` command.

```text
/arg taps false
/arg delay 0.2
/arg f1 /close
/arg custom_prompts [one = prompt one, two = prompt two]
```

> **Warning:** Not all argument changes take effect immediately, and some may cause instability.

---

## Argfile <a name="argfile"></a>

Point to a JSON file that overrides default arguments:

```text
--argfile ~/args.json
```

Example:

```json
{
    "aliases": [
        "gpt /loadconfig gpt",
        "gem /loadconfig gem",
        "pro /loadconfig pro",
        "think /promptforce Tell something interesting you thought about ((noun))...",
        "listen /notify Listen to this",
        "talk /listen & /think"
    ],
    "custom_prompts": [
        "In Spanish = Explain ((words)) in spanish",
        "In Japanese = Explain ((words)) in japanese"
    ],
    "tasks": [
        "2h /talk"
    ],
    "variables": [
        "name George",
        "num 1200"
    ]
}
```

---

## Loading <a name="loading"></a>

Save and restore your current configuration or session through the main menu or via commands.

- Save config: `/saveconfig` or `/saveconfig books`
- Save session: `/savesession` or `/savesession books`
- Load config: `/loadconfig books`
- Load session: `/loadsession books`

If no name is provided, a file picker appears.

- **Config** = all current widget settings.
- **Session** = all open tabs and their contents.

---

## Custom Prompts <a name="custom"></a>

Clicking highlighted words opens a context menu with several options. You can register **Custom Prompts** to explain selected words in special ways.

Use keywords such as `((words))` in your prompt template:

```text
--custom-prompt Spanish="Shortly explain ((words)) in Spanish"
```

![](img/spanish.png)

---

## Palette <a name="palette"></a>

In addition to typing commands in the input box (which supports **Tab** autocompletion), you can open the **Command Palette**.

Spawn it by pressing **Ctrl** twice in quick succession, via the main menu, or with `/palette`. Type to filter the list.

![](img/palette.png)

---

## Double Taps <a name="taps"></a>

Pressing **Ctrl** twice quickly executes a configurable command. By default, this opens the Command Palette.

---

## Gestures <a name="gestures"></a>

Four mouse gestures—**up**, **down**, **left**, and **right**—can be mapped to commands.

Hold the right mouse button, move in a direction, and release to trigger the gesture. By default, up/down scroll the conversation and left/right switch tabs.

---

## Variables <a name="variables"></a>

Define reusable variables that are expanded in your input before sending.

```text
/set name George
```

Then type:

```text
Who is $name?
```

This is submitted as `Who is George?`.

Manage variables with `/set`, `/unset`, and `/var`. You can predefine variables at startup:

```text
--var "name George" --var "num 1200"
```

Change the prefix if desired:

```text
--variable-prefix @
```

Variables also work in the **Model** field.

---

## Files <a name="files"></a>

There is an editor to paste file paths.

It also supports selecting tabs to reference.

These are used for context in the prompts.

This is located on the bottom right or with `/files`.

![](img/listbox.png)

---

## Themes <a name="themes"></a>

There are various color themes are available:

- Grey
- Red
- Green
- Purple
- Melt
- Contrast
- Light
- Dark

Switch themes from the main menu or with `/theme`.

You can also customize border appearance:

```text
--border-size 2
--border-color #ff0000
--border-effect
--border-effect-color #00ff00
```

And there are other `theme_` args.

The border effect briefly changes the border color when a response starts streaming, then reverts when finished.

See [screenshots](themes.md)

---

## Compact <a name="compact"></a>

Compact mode hides selected widgets for a less cluttered interface. Toggle it from the main menu, with **F8**, with `/compact`, or via `--compact`.

Use additional arguments to choose exactly which panels are hidden in compact mode.

---

## Autoscroll <a name="autoscroll"></a>

Autoscroll slowly moves the conversation view up or down so you can read hands-free.

Activate it by clicking **Autoscroll** in the **Go To Bottom** panel, with `/autoscroll` (optionally pass `up` or `down`), with **F9** / **Shift + F9**, or by middle-clicking the **Top** button.

Side buttons adjust the scroll speed. The button changes color while autoscroll is active and automatically disables when the end is reached or when you scroll manually. Use `--no-autoscroll-interrupt` to prevent manual scrolling from stopping it.

---

## Join Lines <a name="join"></a>

Join multiple lines with a custom character for a more compact presentation.

```
Sentence One
Sentence Two
Sentence Three
```

Becomes:

```text
Sentence One 👾 Sentence Two 👾 Sentence Three
```

Enable for user or AI text with `--join-lines-user` and `--join-lines-ai`. Change the separator:

```text
--join-lines-char 😀
```

Triple-backtick code blocks are left intact. Use `--clean-lines-ai` to collapse multiple consecutive empty lines into one.

---

## Pins <a name="pins"></a>

Pin important tabs so they are easy to find and protect from bulk closes.

- Pin/unpin via the tab context menu or with `/pin`, `/unpin`, and `/togglepin`.
- View all pinned tabs in the dedicated pin list.
- Close only normal tabs or only pins as needed.

---

## Lockets <a name="lockets"></a>

Lockets let you pass private data to the AI without displaying it on screen. This is useful for sensitive information such as passwords or personal details that you need the AI to reference but do not want visible in the interface.

Register lockets at startup:

```text
--locket name some_command
```

Use them like this:

```text
/locket date What is the current weekday?
/locket joe What ice cream does he like?
```

The command (`some_command`) fetches the private data, injects it into the prompt context, and keeps it off-screen.

---

## Repeat <a name="repeat"></a>

Right-click any message to access **Repeat** options. This re-runs the prompt from that point, optionally truncating the conversation history. It is a quick way to compare how different models respond to the same input.

---

## Keywords <a name="keywords"></a>

Special keywords can be used in commands, inputs, and the system prompt.

| Keyword | Description |
|---------|-------------|
| `((name_user))` | Your display name |
| `((name_ai))` | The AI's display name |
| `((date))` | Current date |
| `((now))` | Current Unix timestamp |
| `((name))` | Current tab name |
| `((noun))` | Random noun |

**Uselinks:** `%@some text%@` creates clickable links that prompt the AI directly when clicked.

---

## Tips <a name="tips"></a>

- Right-click inputs such as **Model** or **Input** to see recently used items; middle-click an item to remove it from the list.
- Three scrollable panels sit at the top. Click the side arrows or scroll the mouse wheel to navigate them. Middle-click an arrow to jump instantly to that end.
- Use `/like` and `/dislike` to provide quick feedback.
- Not all configuration options are visible in the GUI. See [`config.py`](meltdown/config.py) for the full set of widgets you can modify with `/config`.

---

## Search <a name="search"></a>

When enabled, the AI can use a search engine to look up information online. Availability depends on the model.

---

## Memory <a name="memory"></a>

An experimental tool that lets the AI read and write files to store information across conversations. The AI may need explicit instructions to use it.

---

## Next <a name="next"></a>

Queue prompts for later without interrupting your current task.

```text
/next What is the speed of a falcon?
```

When you are ready, run `/next` again to populate the input box with the saved prompt. Any number of items can be queued; they are removed after use.

---

## Up & Down <a name="updown"></a>

The **Up** and **Down** buttons at the bottom jump between major steps in the conversation: user prompts, AI responses, and the points immediately after `thinking` blocks.

---

## Thinking <a name="thinking"></a>

The AI's thought process can be shown or hidden; control this via arguments.

Meltdown supports models such as **DeepSeek** that embed thoughts directly in the response, as well as models such as **Kimi** that expose thoughts through `reasoning_content`.

You can also configure whether logs and uploads include the thought process.

---

## Tool Calling <a name="toolcalling"></a>

Meltdown supports tool calling for compatible models. Currently available: an **Internet Search** tool. Enable or disable it directly in the interface.

---

## Spellcheck <a name="spellcheck"></a>

A lightweight spellchecker underlines misspelled words in text boxes. It checks words at least `config.spellcheck_min_length` characters long (default: 5). Right-click a highlighted word to see suggestions.

![](img/spellcheck.png)

---

## Meta <a name="meta"></a>

Meltdown can introspect its own commands and arguments, letting you ask questions about them directly.

- `/metacmds` — lists and describes commands
- `/metargs` — lists and describes arguments

![](img/meta.png)

---

## Fragments <a name="fragments"></a>

Fragments are modular plugins for the system prompt. Edit them alongside the main system prompt via the main menu.

Example:

```text
[[code]]
Use snake_case.
Do not add semicolons.

[[news]]
Fetch news from the BBC.
Avoid paywalled sites.
```

Here, `code` and `news` are fragment names. Typing `[[code]] write a function` injects the `[[code]]` lines into the system prompt for that request only. Multiple fragments can be combined in a single prompt.

---

## Drag and Drop <a name="dragdrop"></a>

Full drag-and-drop support is provided by `tkinterdnd2`. Drop text into the input field and files into the files field.

If this causes issues, disable it with `--no-drag-and-drop`.

---

## Summarize <a name="summarize"></a>

Every conversation can be summarized by the current model through the context menu, or through the `/summarize` command.

The prompt can be configured as an argument.

`args.summarize_prompt` = "Summarize this, without addressing me. Take into account the whole text, not just the last part."

This opens a new tab and starts summarizing the source tab.

The content of the tab being summarized is not shown.

---

## Concurrency <a name="concurrency"></a>

Multiple model tasks can run at the same time.

At the same time if remote, and locked/queued if local.

---

## Models <a name="models"></a>

There is a widget to list models.

The first model is the one used by default.

Right clicking `Send` shows a menu to use specific models or all of them at once.

---

## Documents <a name="documents"></a>

There is a tool to instruct the AI to create documents.

These can be simple text files that don't require special programs to build.

The path is printed and they can be opened.

---

## Clipboard <a name="clipboard"></a>

There is a tool to allow the AI to read from and write to your clipboard.

Enable this if you want the AI to read your copied text or place text directly into your clipboard.

---

## Top Buttons <a name="topbuttons"></a>

More top buttons can be added with the `--top-button` command.

For example `--top-button "Prev findallprev"`

A third argument can be used to define the background color.

For instance `--top-button "Melt uploadmelt yellow"`

Hex and RGB formats are also supported.

The text color is deduced automatically.

---

## Tables <a name="tables"></a>

ASCII tables get transformed into an embedded widget.

![](img/tables.png)

It support copying json, raw, and tab separated values.

There is a pipe button to run a command with the data, which spawns a terminal.

---

## Languages <a name="languages"></a>

There are 23 languages supported:

English, Spanish, Russian, Japanese, Italian, French, German, Chinese, Vietnamese, Korean, Portuguese, Turkish, Hindi, Polish, Indonesian, Norwegian, Swedish, Dutch, Icelandic, Danish, Finnish, Swahili, Quechua

To switch to one you must do it at startup:

`--language japanese`

This changes the text of the interface and the messages as much as possible.

The translations might not be perfect, but they can help, and be perfected over time.

---

## Select Next <a name="selectnext"></a>

When a word is highlighted, doing `ctrl+d` highlights the next occurrences.

---

## Model Fallbacks <a name="modelfallbacks"></a>

If `--model-fallbacks` is used, then the whole model list is considered if the first model fails.

For instance if the first model fails for some reason, the second model is used, and so on.

---

## Model Names <a name="modelnames"></a>

If `--model-as-name` is used, the name of the model is used as the prompt name,
instead of using the `ai name`.

For instance:

🫠 grok-4.20 : ¡Hola!

---

## Back Button <a name="backbutton"></a>

There is a `Back` button to go back to recently visited tabs.

So you can view some conversation and press it to go back to where you were.

If you press it multiple times it keeps going back in history.

To adjust the debouncer delay for this you can use `--back-delay`.

Can also use the `/back` command.

---

## Auto Title <a name="autotitle"></a>

The tab's title can be set automatically.

To do this, enable `args.auto_title`.

And define `args.title_model` to a quick model that will be responsible for this.

---

## Scripts <a name="scripts"></a>

There is a script system based in python.

Scripts are stored in `args.scripts_dir`.

This could  be `~/meltdown/scripts`.

The script can do whatever python can do, but also interface with the client.

Check the api [here.](scripts.md)

---

Here's an example script that checks `AUR` pkgbuilds:

```python
# This a Meltdown Script to check AUR pkgbuilds
# It uses the api to get input and to do the prompt

import urllib.request
import urllib.error
import tempfile

def main(api):
    target = api.get_input("Check AUR Package")

    if not target:
        return

    api.command("echo", f"Checking the `{target}` package.")
    url = f"https://aur.archlinux.org/cgit/aur.git/plain/PKGBUILD?h={target}"

    try:
        req = urllib.request.Request(url)

        with urllib.request.urlopen(req) as response:
            pkgbuild_content = response.read().decode("utf-8")

    except urllib.error.URLError as e:
        api.command("print", f"Failed to fetch PKGBUILD: {e}")
        return

    path = api.stash(pkgbuild_content)
    api.command("new", f"AUR: {target}")
    prompt = "Review this PKGBUILD for any security issues, unusual commands, or suspicious network calls."
    ans = api.prompt(prompt, files=[path])
    report = api.stash(ans)
    api.command("new", f"Jap: {target}")
    prompt = "Make a 2 column - | table based on this analysis showing pros and cons"
    api.prompt(prompt, [report])
```

---

Custom `tools` can be registered:

```python
# Example of custom tool registration

def my_custom_weather_tool(location: str) -> str:
    print(f"Executing custom tool for location: {location}")

    if "london" in location.lower():
        return "It is currently raining and 15°C in London."

    return f"It is sunny and 25°C in {location}."

def main(api):
    custom_tools = [
        {
            "type": "function",
            "function": {
                "name": "get_current_weather",
                "description": "Get the current weather in a given location",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "location": {
                            "type": "string",
                            "description": "The city and state, e.g. San Francisco, CA",
                        }
                    },
                    "required": ["location"],
                },
            },
        }
    ]

    custom_toolfuncs = {"get_current_weather": my_custom_weather_tool}
    prompt_text = "What is the weather like in London?"

    api.prompt(
        text=prompt_text,
        custom_tools=custom_tools,
        custom_toolfuncs=custom_toolfuncs,
    )
```

---

## Smart Scrolling <a name="smartscrolling"></a>

Snippets and Tables by default don't scroll on wheel.

This is to not interrupt the normal wheel scroll of the document.

This can be controlled with:

`args.snippets_wheel_vertical`

`args.snippets_wheel_horizontal`

`args.tables_wheel_horizontal`

`args.tabels_wheel_horizontal`

However there is a scroll zone at the scrollbars to allow normal scroll on wheel.

For instance the mouse just has to be close to the scrollbar for wheel to work.

This is controlled by `args.scrollbar_hover_area`