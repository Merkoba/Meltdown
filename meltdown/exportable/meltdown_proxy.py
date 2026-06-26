import sys
import json
import importlib.util

class MeltdownError(Exception):
    pass

class MeltdownAPI:
    def __init__(self):
        self.f_out = sys.stdout
        self.f_in = sys.stdin
        sys.stdout = sys.stderr

    def _call(self, method, **kwargs):
        req = json.dumps({"method": method, "kwargs": kwargs})
        self.f_out.write(req + "\n")
        self.f_out.flush()
        res_line = self.f_in.readline()

        if not res_line:
            sys.exit(0)

        res = json.loads(res_line)

        if "error" in res:
            raise MeltdownError(res["error"])

        return res.get("result")

    def choose(self, title, options, docked=True):
        return self._call("choose", **{"title": title, "options": options, "docked": docked})

    def command(self, cmd='', argument=None):
        return self._call("command", **{"cmd": cmd, "argument": argument})

    def command_async(self, cmd='', argument=None):
        return self._call("command_async", **{"cmd": cmd, "argument": argument})

    def documents_dir(self):
        return self._call("documents_dir", **{})

    def echo(self, text):
        return self._call("echo", **{"text": text})

    def get_arg(self, key):
        return self._call("get_arg", **{"key": key})

    def get_clipboard(self):
        return self._call("get_clipboard", **{})

    def get_config(self, key):
        return self._call("get_config", **{"key": key})

    def get_input(self, title='Enter Text'):
        return self._call("get_input", **{"title": title})

    def get_json(self):
        return self._call("get_json", **{})

    def get_markdown(self):
        return self._call("get_markdown", **{})

    def get_raw(self):
        return self._call("get_raw", **{})

    def get_selected(self):
        return self._call("get_selected", **{})

    def get_text(self):
        return self._call("get_text", **{})

    def images_dir(self):
        return self._call("images_dir", **{})

    def logs_dir(self):
        return self._call("logs_dir", **{})

    def pick_file(self):
        return self._call("pick_file", **{})

    def pick_files(self):
        return self._call("pick_files", **{})

    def print(self, text):
        return self._call("print", **{"text": text})

    def prompt(self, text='', files=None, model='', system='', parameters='', custom_tools=None, custom_toolfuncs=None, background=False):
        return self._call("prompt", **{"text": text, "files": files, "model": model, "system": system, "parameters": parameters, "custom_tools": custom_tools, "custom_toolfuncs": custom_toolfuncs, "background": background})

    def scripts_dir(self):
        return self._call("scripts_dir", **{})

    def set_clipboard(self, text):
        return self._call("set_clipboard", **{"text": text})

    def sleep(self, ms=0):
        return self._call("sleep", **{"ms": ms})

    def stash(self, text, extension='txt'):
        return self._call("stash", **{"text": text, "extension": extension})

    def tempfile(self, text, extension='txt'):
        return self._call("tempfile", **{"text": text, "extension": extension})

    def textbox(self, title='Enter Text'):
        return self._call("textbox", **{"title": title})

    def upload(self, title, text):
        return self._call("upload", **{"title": title, "text": text})


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(1)

    script_path = sys.argv[1]
    sys.argv = [script_path, *sys.argv[2:]]
    api = MeltdownAPI()
    spec = importlib.util.spec_from_file_location("script_module", script_path)

    if spec and spec.loader:
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)

        if hasattr(module, "main"):
            module.main(api)
