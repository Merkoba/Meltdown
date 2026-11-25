# Scripts

How to use the MeltdownAPI in your scripts.

## Usage

Every script must define a `main(api)` function as its entry point. The `api` argument is an instance of `MeltdownAPI`.

```python
def main(api):
    api.prompt("How are you?")
```

You can pass an argument string like:

`/script sum 2 + 2`

`/script greet Joe`

In the script you can access `api.argument`

---

## Functions

Here are the available functions you can use in your scripts:

---

### choose

`choose(self, title: 'str', options: 'list[Any]', docked: 'bool' = True) -> 'Any | None'`

Show a dialog with action buttons and execute the chosen option

`options` should be a list of labels to present and their value

If docked is True then the options appear at the bottom instead of as a modal

It returns the selected option's value or None

---

### clear

`clear(self) -> 'None'`

Clear the conversation in the script's tab

---

### command

`command(self, cmd: 'str' = '', argument: 'str | None' = None) -> 'None'`

Run any of the available commands synchronously

---

### command_async

`command_async(self, cmd: 'str' = '', argument: 'str | None' = None) -> 'None'`

Run any of the available commands asynchronously

---

### documents_dir

`documents_dir(self) -> 'str'`

Get the absolute path to the documents directory, suitable for saving generated documents

---

### echo

`echo(self, text: 'str') -> 'None'`

Print text to the user interface

Use this for temporary or progress-related messages

---

### fork

`fork(self, text: 'str' = '') -> 'None'`

Fork the current tab into a new tab

---

### generator_end

`generator_end(self, background: 'bool' = False) -> 'str'`

End a running generator response started with generator_start and return the full text

---

### generator_insert

`generator_insert(self, text: 'str') -> 'None'`

Insert text into a running generator response started with generator_start

---

### get_arg

`get_arg(self, key: 'str') -> 'str'`

Get the value of an argument

---

### get_clipboard

`get_clipboard(self) -> 'str'`

Get the text from the clipboard

---

### get_config

`get_config(self, key: 'str') -> 'str'`

Get the value of a config

---

### get_input

`get_input(self, title: 'str' = 'Enter Text') -> 'str'`

Show a dialog to get input from the user

---

### get_json

`get_json(self) -> 'str'`

Get the conversation in json format

---

### get_markdown

`get_markdown(self) -> 'str'`

Get the conversation in markdown format

---

### get_raw

`get_raw(self) -> 'str'`

Get the conversation in raw format

---

### get_selected

`get_selected(self) -> 'str'`

Get the selected text anywhere (defaults to current tab)

---

### get_text

`get_text(self) -> 'str'`

Get the conversation in text format

---

### images_dir

`images_dir(self) -> 'str'`

Get the absolute path to the images directory, suitable for saving generated images

---

### log

`log(self, format_: 'str' = 'text', thoughts: 'str' = 'auto', silent: 'bool' = False) -> 'str'`

Save a log file with the conversation and get its path"

format_ can be text, markdown, or json

thoughts can be auto, on, off, or toggle

If silent is True then it will not show feedback

---

### logs_dir

`logs_dir(self) -> 'str'`

Get the absolute path to the logs directory, suitable for storing text logs

---

### make_commandlink

`make_commandlink(self, command: 'str', label: 'str') -> 'str'`

Make a commandlink for the given command and label

---

### make_filelink

`make_filelink(self, path: 'str', label: 'str') -> 'str'`

Make a filelink for the given path and label

---

### make_image

`make_image(self, prompt: 'str') -> 'str'`

Generate an image from a prompt and return the response

---

### make_promptlink

`make_promptlink(self, prompt: 'str', label: 'str') -> 'str'`

Make a promptlink for the given text

---

### make_scriptlink

`make_scriptlink(self, script_name: 'str', label: 'str') -> 'str'`

Make a scriptlink for the given script_name and label

---

### make_tablink

`make_tablink(self, tab_id: 'str', label: 'str') -> 'str'`

Make a tablink for the given tab_id and label

---

### message

`message(self, text: 'str') -> 'None'`

Show a message dialog with the given text

---

### msgbox

`msgbox(self, title: 'str', text: 'str') -> 'None'`

Show a message box with the given title and text

---

### new_tab

`new_tab(self, title: 'str', position: 'str' = 'end') -> 'None'`

Create a new tab with the given title and position

Position can be "start" or "end"

---

### pick_file

`pick_file(self, initial_dir: 'str | None' = None) -> 'str'`

Pick a file to get its path

You can optionally specify a starting directory with initial_dir

---

### pick_files

`pick_files(self, initial_dir: 'str | None' = None) -> 'list[str]'`

Pick files to get their path

You can optionally specify a starting directory with initial_dir

---

### print

`print(self, text: 'str') -> 'None'`

Print text to the user interface

Use this for results or text that needs to be persistent

---

### prompt

`prompt(self, text: 'str' = '', files: 'list[str] | None' = None, model: 'str | list[str]' = '', system: 'str' = '', parameters: 'str' = '', characters: 'str' = '', custom_tools: 'list[dict[str, str]] | None' = None, custom_toolfuncs: 'dict[str, str] | None' = None, background: 'bool' = False, scroll: 'bool | None' = None, scroll_anchor: 'bool | None' = None, autoscroll: 'bool' = False, show_prompt: 'bool' = True, skip_history: 'bool' = False, no_history: 'bool' = False, title: 'str' = '', prepend: 'str' = '', append: 'str' = '', name_ai: 'str' = '', avatar_ai: 'str' = '', portrait: 'str' = '', generator: 'bool' = False, history: 'int | None' = None, history_items: 'list[dict[str, str]] | None' = None, max_tokens: 'int | None' = None, temperature: 'float | None' = None, seed: 'int | None' = None) -> 'str'`

Prompt a model and block until the stream finishes, returning the text

Text is the prompt text to send to the model

You can include files like [path1, path2, path3]

You can define a specific model to use, or a list (first is primary, rest are fallbacks)

You can define a specific system prompt to use

You can define specific model parameters to use

You can define the characters sheet to use

You can include custom tool definitions and their functions

You can use background=True to get inference in a quiet way that is not shown or logged

You can use scroll=False to prevent the tab from scrolling on progress and on end

You can use scroll_anchor=False to prevent the scroll anchor from stopping auto-scroll when reaching the top

You can use autoscroll=True to activate autoscroll after the stream finishes

You can use show_prompt=False to prevent the prompt from being shown

You can use no_history=True to avoid using the conversation as context

You can use title to set a title for the tab

You can use prepend for text that is prepended to the prompt internally

You can use append for text that is appended to the prompt internally

You can use name_ai to set a custom AI name for the message

You can use portrait to set a custom AI portrait for the message

You can use generator to run the prompt as a text generator

You can use history to set the number of messages to keep in history

You can use history_items to inject custom history as a list of {"user": ..., "ai": ...} dicts

You can use max_tokens to set the maximum number of tokens for the model

You can use temperature to set the sampling temperature for the model

You can use seed to set the random seed for the model

You can use skip_history=True to create items that are not considered in the context

---

### rename_tab

`rename_tab(self, title: 'str') -> 'None'`

Rename the script's tab

---

### scripts_dir

`scripts_dir(self) -> 'str'`

Get the absolute path to the scripts directory, suitable for saving generated scripts

---

### set_clipboard

`set_clipboard(self, text: 'str') -> 'None'`

Set the text to the clipboard

---

### sleep

`sleep(self, ms: 'int' = 0) -> 'None'`

Sleep this amount of milliseconds before continuing

---

### start_autoscroll

`start_autoscroll(self, direction: 'str' = 'down', start_delay: 'int | None' = None, delay: 'int | None' = None, persistent: 'bool' = False) -> 'None'`

Start autoscroll in the script's tab

Direction can be "up" or "down"

Start delay is the time in milliseconds to wait before starting autoscroll

Delay is the time in milliseconds between scroll steps

If persistent is True, autoscroll will not stop when reaching boundaries or when scrolled

---

### stash

`stash(self, text: 'str', extension: 'str' = 'txt') -> 'str'`

Save a file to the stash

---

### stash_dir

`stash_dir(self) -> 'str'`

Get the absolute path to the stash directory, suitable for saving temporary files

---

### stop_autoscroll

`stop_autoscroll(self) -> 'None'`

Stop autoscroll in the script's tab

---

### tempfile

`tempfile(self, text: 'str', extension: 'str' = 'txt') -> 'str'`

Save a temporary file

---

### textbox

`textbox(self, title: 'str' = 'Input Text', value: 'str' = '') -> 'str'`

Show a textbox with the given title and value

This is used to get user input

---

### upload

`upload(self, title: 'str' = 'Upload', text: 'str' = '', mode: 'str' = 'all', format_: 'str' = 'markdown', include_prompt: 'bool' = True, include_thoughts: 'bool' = False, silent: 'bool' = False) -> 'dict[str, str]'`

Upload text to Melt and get the URL and password

If given text it will upload that directly else it uses the conversation

mode can be 'all' or 'first' or 'last' in terms of messages

format_ can  be 'markdown' or 'text' or 'json' or 'raw'

include_prompt controls whether the user prompt is included

include_thoughts controls whether the AI thoughts are included

if silent is True then it will not show any dialogs or messages

---

## Instructions to AI

Use `api.print(text)` to show results.

Use `api.echo(text)` for temporary or progress-related messages.

No need to print the response of a prompt since it is printed automatically unless background=True is used.

The user runs a script with `/script name [argument:optional]`.

The api receives `api.argument` which is a string with everything after `/script name`.
