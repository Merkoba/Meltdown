# Scripts

## Usage

Every script must define a `main(api)` function as its entry point. The `api` argument is an instance of `MeltdownAPI`.

```python
def main(api):
    ...
```

Don't add linebreaks to prints.

## Properties

Here are the available properties you can use in your scripts:

### documents_dir

Get the absolute path to the documents directory, suitable for saving generated documents.

---

### images_dir

Get the absolute path to the images directory, suitable for saving generated images.

---

### logs_dir

Get the absolute path to the logs directory, suitable for storing text logs.

---

### scripts_dir

Get the absolute path to the scripts directory, suitable for saving generated scripts.

---

## Functions

Here are the available functions you can use in your scripts:

---

### command

`command(self, cmd: 'str' = '', argument: 'str | None' = None) -> 'None'`

Run any of the available commands synchronously

---

### command_async

`command_async(self, cmd: 'str' = '', argument: 'str | None' = None) -> 'None'`

Run any of the available commands asynchronously

---

### conversation

`conversation(self) -> 'Any'`

Get the current conversation object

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

### get_text

`get_text(self) -> 'str'`

Get the conversation in text format

---

### pick_file

`pick_file(self) -> 'str'`

Pick a file to get its path

---

### pick_files

`pick_files(self) -> 'list[str]'`

Pick files to get their path

---

### prompt

`prompt(self, text: 'str' = '', files: 'list[str] | None' = None, model: 'str' = '', custom_tools: 'list[dict[str, Any]] | None' = None, custom_toolfuncs: 'dict[str, Any] | None' = None) -> 'str'`

Prompt a model and block until the stream finishes, returning the text

---

### sleep

`sleep(self, ms: 'int' = 0) -> 'None'`

Sleep this amount of milliseconds before continuing

---

### stash

`stash(self, text: 'str', extension: 'str' = 'txt') -> 'str'`

Save a file to the stash

---

### tempfile

`tempfile(self, text: 'str', extension: 'str' = 'txt') -> 'str'`

Save a temporary file

---

### textbox

`textbox(self, title: 'str' = 'Enter Text') -> 'str'`

Show a textbox to get input from the user
