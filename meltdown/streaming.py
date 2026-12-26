from __future__ import annotations

# Standard
import os
import time
import random
import warnings
import logging

os.environ["LITELLM_LOCAL_MODEL_COST_MAP"] = "True"
os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
os.environ.setdefault("HF_TOKEN", "no_actual_token")
os.environ["HF_HUB_VERBOSITY"] = "error"
warnings.filterwarnings("ignore", category=UserWarning, module="huggingface_hub.*")
logging.getLogger("huggingface_hub").setLevel(logging.ERROR)

import json
import threading
from pathlib import Path
from typing import Any

# Libraries
import requests  # type: ignore
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from litellm.types.utils import ModelResponse
    from litellm.litellm_core_utils.streaming_handler import CustomStreamWrapper
    from .models import Models

# Modules
from .app import app
from .args import args
from .config import config
from .display import display
from .utils import utils
from .files import files as filesctrl
from .session import Item
from .filecontrol import filecontrol
from .modelcontrol import modelcontrol
from .job import Job, PromptArg
from .fragments import fragments
from .characters import characters

ToolCallsBuffer = dict[str, dict[str, Any]]


class StreamHandler:
    def __init__(self, models: Models) -> None:
        self.models = models

    def prepare_stream(
        self,
        job: Job,
    ) -> tuple[list[dict[str, Any]], Item] | None:
        model = job.model

        if not model:
            return None

        prompt_text = job.prompt_text
        prompt_user = job.prompt_user
        tab_id = job.tab_id

        for pf in job.files:
            if utils.is_tab_page(pf):
                continue

            if (not utils.is_url(pf)) and (not Path(pf).exists()):
                display.print(f"{app.lang('file_not_found')}: {pf}")
                return None

        original_text = prompt_text

        if (not prompt_text) and (not job.files):
            return None

        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return None

        if tabconvo.tab.mode == "ignore":
            return None

        log_dict: dict[str, Any] = {}
        log_dict["date"] = utils.now()
        log_dict["user"] = prompt_user if prompt_user else prompt_text
        log_dict["files"] = job.files
        log_dict["model"] = model
        log_dict["seed"] = job.seed
        log_dict["history"] = job.history
        log_dict["max_tokens"] = job.max_tokens
        log_dict["temperature"] = job.temperature
        log_dict["prepend"] = job.prepend
        log_dict["append"] = job.append
        log_dict["name_ai"] = job.name_ai
        log_dict["avatar_ai"] = job.avatar_ai
        log_dict["show_prompt"] = job.show_prompt
        log_dict["skip_history"] = job.skip_history

        # Temporary
        log_dict["ai"] = ""
        log_dict["duration"] = 0
        log_dict["tokens_per_second"] = 0

        messages: list[dict[str, Any]] = []
        messages.append({"role": "system", "content": job.system})
        character = characters.get_section(job.characters, job.name_ai)

        if character:
            character = fragments.replace(character)
            char_info = f"Adopt the following persona and behavioral guidelines for all your responses:\n\n{character}"
            messages.append({"role": "system", "content": char_info})

        if config.memory_tool == "yes":
            try:
                memories = self.models.tools.memory_list_files()

                memory_block = {
                    "role": "system",
                    "content": f"Current memory files status: {json.dumps(memories, indent=2)}",
                    "cache_control": {"type": "ephemeral"},
                }

                messages.append(memory_block)
            except Exception:
                pass

        history_items: list[Any] = []
        custom_history = False

        if job.history_items:
            history_items = job.history_items
            custom_history = True
        elif tabconvo.convo.items and job.history and (not job.no_history):
            history_items = tabconvo.convo.items

        if history_items:
            if not custom_history:
                if job.history_cutoff >= 0:
                    history_items = history_items[: job.history_cutoff]

                history_items = history_items[-abs(job.history) :]

            for item in history_items:
                if isinstance(item, dict):
                    user_value = item.get("user", "")
                    ai_value = item.get("ai", "")
                else:
                    if item.skip_history or item.is_image:
                        continue

                    user_value = getattr(item, "user", "")
                    ai_value = getattr(item, "ai", "")

                if args.strip_thoughts:
                    ai_value = utils.strip_thoughts(ai_value)

                if (not user_value) or (not ai_value):
                    continue

                if self.models.long_url(user_value) or self.models.long_url(ai_value):
                    continue

                user_value = fragments.replace(user_value)
                user_value = utils.replace_keywords(user_value)
                messages.append({"role": "user", "content": user_value})
                messages.append({"role": "assistant", "content": ai_value})

        prompt_text = utils.replace_keywords(prompt_text)

        if (not prompt_text) and (not job.files):
            return None

        tab_files = []
        image_files = []
        text_files = []

        for pf in job.files:
            is_tab = False
            is_image = False
            ext = Path(pf).suffix.lower()

            if utils.is_tab_page(pf):
                is_tab = True
            elif ext in [".png", ".jpg", ".jpeg", ".webp", ".gif"]:
                is_image = True
            elif utils.is_url(pf):
                if any(
                    pf.lower().endswith(e)
                    for e in [".png", ".jpg", ".jpeg", ".webp", ".gif"]
                ):
                    is_image = True

            if is_tab:
                tab_files.append(pf)
            elif is_image:
                image_files.append(pf)
            else:
                text_files.append(pf)

        combined_tab_text = ""

        for tbf in tab_files:
            ref_conv_id, ref_conv_mode = utils.extract_tab_page(tbf)

            if not ref_conv_id:
                continue

            from .session import session

            convo = session.get_conversation(ref_conv_id)

            if convo:
                tb_items = convo.items

                if tb_items:
                    if ref_conv_mode == "first":
                        tb_items = tb_items[:1]
                    elif ref_conv_mode == "last":
                        tb_items = tb_items[-1:]

                    combined_tab_text += "The following is a past conversation provided to you as context:\n\n"

                    for rfi in tb_items:
                        combined_tab_text += f"User: {rfi.user}\n\n"
                        combined_tab_text += f"AI: {rfi.ai}\n\n"

                    combined_tab_text += "--- End of conversation ---\n\n"
                else:
                    tab = display.get_tab_by_conversation_id(ref_conv_id)

                    if tab:
                        tab_text = display.get_text(tab.tab_id)

                        if tab_text:
                            combined_tab_text += f"The following is a text tab provided to you as context:\n\n{tab_text}\n\n--- End of text tab ---\n\n"

        if combined_tab_text:
            messages.append({"role": "user", "content": combined_tab_text.strip()})

        for tf in text_files:
            file_text = self.models.read_file(tf)

            if file_text:
                content = f"The following is a file: {tf}\n\n{file_text}\n\n--- End of file ---"
                messages.append({"role": "user", "content": content})

        ptext = prompt_text

        if job.prepend:
            ptext = f"{job.prepend}\n\n{ptext}"

        if job.append:
            ptext = f"{ptext}\n\n{job.append}"

        if image_files:
            content_items = []

            for img in image_files:
                if not utils.is_url(img):
                    converted = self.models.image_to_base64(img)

                    if not converted:
                        return None

                    img_url = converted
                else:
                    img_url = img

                content_items.append(
                    {"type": "image_url", "image_url": {"url": img_url}}
                )

            content_items.append({"type": "text", "text": ptext})
            messages.append({"role": "user", "content": content_items})
        else:
            messages.append({"role": "user", "content": ptext})

        o_text = prompt_user if prompt_user else original_text

        if not prompt_user:
            prompt_user = prompt_text

        input_tokens = 0

        for m in messages:
            content = m.get("content", "")

            if isinstance(content, str):
                input_tokens += len(content) // 4
            elif isinstance(content, list):
                for c in content:
                    if isinstance(c, dict):
                        if c.get("type") == "text":
                            text = c.get("text", "")

                            if isinstance(text, str):
                                input_tokens += len(text) // 4
                        elif c.get("type") == "image_url":
                            input_tokens += 1000

        log_dict["input_tokens"] = input_tokens

        if not job.background:
            if job.show_prompt:
                app.root.after(
                    0,
                    lambda t=tab_id, txt=prompt_user, orig=o_text, f=job.files, m=model, b=job.scroll: (
                        display.prompt(
                            "user",
                            text=txt,
                            tab_id=t,
                            original=orig,
                            files=f,
                            model=m,
                            to_bottom=b,
                        )
                    ),
                )

            app.root.after(
                0,
                lambda t=tab_id, txt=args.thinking_text, m=model, n=job.name_ai, a=job.avatar_ai, b=job.scroll: (
                    display.prompt(
                        "ai",
                        text=txt,
                        tab_id=t,
                        model=m,
                        name_ai=n,
                        avatar_ai=a,
                        to_bottom=b,
                    )
                ),
            )

            convo_item = tabconvo.convo.add(log_dict)
        else:
            convo_item = Item.from_dict(log_dict)

        app.root.after(0, lambda t=tab_id: display.stream_started(t))
        return messages, convo_item

    def do_stream(
        self,
        job: Job,
        stop_event: threading.Event,
        prepared: tuple[list[dict[str, str]], Item],
    ) -> None:
        import litellm
        from litellm import completion

        from litellm.exceptions import (
            AuthenticationError,
            APIConnectionError,
            MidStreamFallbackError,
        )

        # Removed in newer litellm versions, still disables it on older ones
        litellm.telemetry = False  # pyright: ignore[reportAttributeAccessIssue]

        litellm.drop_params = True
        litellm.suppress_debug_info = not args.debug_litellm

        if args.debug_litellm:
            litellm._turn_on_debug()  # type: ignore

        if not prepared:
            return

        model = job.model
        tab_id = job.tab_id

        if not model:
            return

        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        stream_count = self.models.next_debug_count("stream")

        self.models.debug_print(
            f"stream start count={stream_count} tab={tab_id} model={model}"
        )

        # This runs in a worker thread, so widget/config updates
        # are scheduled on the Tk main loop.
        if job.files:
            flat_files = utils.flatten_list(job.files)

            def update_files() -> None:
                for f in flat_files:
                    filesctrl.add_file(f)

                if args.clear_files_on_submit:
                    filecontrol.clear()

            app.root.after(0, update_files)

        now = utils.now()
        messages, convo_item = prepared

        with self.models.lock:
            self.models.stream_loading_tabs.add(tab_id)

        if job.title:
            app.root.after(
                0,
                lambda t=tab_id, txt=job.title: display.do_rename_tab(  # type: ignore
                    t, txt, is_auto=True
                ),
            )
        elif args.auto_title:
            if len(tabconvo.convo.items) == 1:
                if not tabconvo.tab.named:
                    threading.Thread(
                        target=lambda: self.generate_title(tab_id, job, model),
                        daemon=True,
                    ).start()

        models_to_try = [model]

        if job.fallback_models:
            models_to_try.extend(
                fb_model for fb_model in job.fallback_models if fb_model != model
            )
        elif job.fallbacks:
            models_to_try.extend(
                fb_model for fb_model in self.models.get_models() if fb_model != model
            )

        output: ModelResponse | CustomStreamWrapper | Any | None = None
        removed_tools = False
        ans = ""
        start_gen = 0.0
        response_models: set[str] = set()
        last_error: BaseException | None = None
        current_model = model
        output_tokens = 0

        for current_model in models_to_try:
            if stop_event.is_set():
                break

            if current_model != model:
                if not self.models.get_api_keys(job, current_model, show_error=False):
                    continue

            job.model = current_model

            gen_config = self.get_gen_config(
                messages, current_model, tab_id=tab_id, job=job
            )

            removed_tools = False
            last_error = None
            success = False
            attempts = 0
            max_attempts = 2

            while attempts < max_attempts:
                if stop_event.is_set():
                    break

                attempts += 1

                try:
                    if current_model == "Generator":
                        output = self.models.get_generator_output(tab_id)
                    else:
                        output = completion(
                            **gen_config,
                            timeout=args.stream_timeout,
                            num_retries=args.stream_retries,
                        )
                except AuthenticationError as e:
                    last_error = e

                    if current_model == models_to_try[-1]:
                        utils.error(e)

                    break
                except BaseException as e:
                    last_error = e

                    is_conn_err = (
                        isinstance(e, (APIConnectionError, MidStreamFallbackError))
                        or "Bad file descriptor" in str(e)
                        or "connection" in str(e).lower()
                    )

                    if is_conn_err and (attempts < max_attempts):
                        time.sleep(0.5)
                        continue

                    if "tools" in gen_config and self.models.tools_not_supported(e):
                        del gen_config["tools"]

                        if "tool_choice" in gen_config:
                            del gen_config["tool_choice"]

                        try:
                            if current_model == "Generator":
                                output = self.models.get_generator_output(tab_id)
                            else:
                                output = completion(
                                    **gen_config,
                                    timeout=args.stream_timeout,
                                )

                            removed_tools = True
                        except BaseException as e2:
                            last_error = e2

                            if current_model == models_to_try[-1]:
                                utils.error(e2)

                            break
                    else:
                        if current_model == models_to_try[-1]:
                            utils.error(e)

                        break

                if stop_event.is_set():
                    break

                if not output:
                    continue

                try:
                    ans, start_gen, response_models, output_tokens = (
                        self.process_stream(output, job, stop_event, messages)
                    )

                    success = True
                    break
                except BaseException as e:
                    last_error = e

                    is_conn_err = (
                        isinstance(e, (APIConnectionError, MidStreamFallbackError))
                        or "Bad file descriptor" in str(e)
                        or "connection" in str(e).lower()
                    )

                    if is_conn_err and (attempts < max_attempts):
                        time.sleep(0.5)
                        continue

                    if current_model == models_to_try[-1]:
                        utils.error(e)

                    break

            if success:
                break

        with self.models.lock:
            self.models.stream_loading_tabs.discard(tab_id)

        if last_error and (not ans) and (not response_models):
            if isinstance(last_error, AuthenticationError):
                if self.models.model_is_custom(job.model):
                    api_base = self.get_gen_config(
                        messages, job.model, tab_id=tab_id, job=job
                    ).get("api_base", "")

                    app.root.after(
                        0, lambda: self.models.prompt_custom_key(api_base, job)
                    )
                else:
                    app.root.after(0, lambda t=tab_id: display.remove_last_ai(t))  # type: ignore

                    app.root.after(
                        0,
                        lambda t=tab_id: display.print(  # type: ignore
                            app.lang("model_auth_error"), tab_id=t
                        ),
                    )
            else:
                app.root.after(
                    0,
                    lambda e=last_error, t=tab_id: display.print(  # type: ignore
                        f"Error: {e}",
                        tab_id=t,
                    ),
                )

            return

        # A stopped stream still keeps what it wrote. It used to be dropped:
        # the text stayed on screen but was never saved, so it was gone after
        # a restart or a refresh and the model never saw it in the history.
        stopped = stop_event.is_set()

        res = self.clean_response(ans)
        now_2 = utils.now()
        duration = now_2 - now

        if res:
            convo_item.model = current_model
            convo_item.ai = res
            convo_item.duration = duration
            tps_duration = duration

            if start_gen > 0:
                stream_duration = now_2 - start_gen

                if stream_duration > 0.2:
                    tps_duration = stream_duration

            tokens_per_second = self.calculate_tokens_per_second(
                res, tps_duration, current_model
            )

            if tokens_per_second is not None:
                convo_item.tokens_per_second = tokens_per_second

            if output_tokens:
                convo_item.output_tokens = output_tokens

            if not job.background:
                app.root.after(0, tabconvo.convo.update)

        # The tab may already be running the next prompt, or be closed,
        # so a stopped stream saves its text and does nothing else.
        if stopped:
            return

        if res:
            self.models.last_response = res
            self.models.tab_responses[tab_id] = res

            if args.durations and (not job.background):
                word = utils.singular_or_plural(
                    duration, app.lang("time_second"), app.lang("time_seconds")
                )

                duration_text = f"{app.lang('duration')}: {duration:.2f} {word}"

                app.root.after(
                    0,
                    lambda t=tab_id, txt=duration_text: display.print(txt, tab_id=t),
                )

        if removed_tools and args.debug:
            app.root.after(
                0,
                lambda t=tab_id: display.print(
                    "(Tools were removed for this to work)", tab_id=t
                ),
            )

        if args.auto_last_model:
            app.root.after(0, lambda m=current_model: modelcontrol.add_model(m))

        self.models.stream_date = now_2

    # pyright: ignore[reportGeneralTypeIssues]
    def process_stream(
        self,
        output: ModelResponse | CustomStreamWrapper,
        job: Job,
        stop_event: threading.Event,
        messages: list[dict[str, Any]],
        iteration: int = 0,
        is_nested: bool = False,
        clear_on_first_token: bool = False,
    ) -> tuple[str, float, set[str], int]:
        from litellm.exceptions import (
            InternalServerError,
            NotFoundError,
            RateLimitError,
            Timeout,
        )

        tab_id = job.tab_id
        broken = False
        in_thinking_block = False
        in_literal_thinking_block = False
        literal_thinking_pending = ""
        first_content = False
        first_token_time = 0.0
        token_printed = False
        buffer_date = 0.0
        tokens: list[str] = []
        reasoning_tokens: list[str] = []
        buffer: list[str] = []
        tool_calls_buffer: ToolCallsBuffer = {}
        has_tool_calls = False
        response_models: set[str] = set()
        max_tokens_reached = False
        tool_call_logged = False
        process_count = self.models.next_debug_count("process_stream")
        portrait_shown = False

        self.models.debug_print(
            f"process_stream start count={process_count} tab={tab_id} "
            f"model={job.model} iteration={iteration} nested={is_nested}"
        )

        def print_buffer() -> None:
            if not len(buffer):
                return

            if not job.background:
                text_to_insert = "".join(buffer)

                app.root.after(
                    0,
                    lambda t=tab_id, txt=text_to_insert, tb=job.scroll: display.insert(
                        txt,
                        tab_id=t,
                        to_bottom=tb,
                    ),
                )

                if args.format_streaming:
                    app.root.after(0, lambda t=tab_id: display.format_streaming(t))

            buffer.clear()

        def is_whitespace_only(token: str) -> bool:
            return (token != "\n") and (not token.strip())

        def add_token(new_token: str) -> None:
            if (new_token == "\n") and (len(tokens) >= 2):
                if (tokens[-2] == "\n") and is_whitespace_only(tokens[-1]):
                    tokens.pop()

            if (new_token == "\n") and (len(tokens) >= 2):
                if (tokens[-1] == "\n") and (tokens[-2] == "\n"):
                    return

            tokens.append(new_token)

        def check_portrait() -> None:
            nonlocal portrait_shown

            if job.background:
                return

            if in_thinking_block:
                return

            if len(tokens) <= 3:
                return

            if job.portrait and args.auto_portrait and (not portrait_shown):
                portrait_shown = True

                app.root.after(
                    0,
                    lambda: characters.show_portrait(job.portrait),
                )

        def append_to_buffer(new_token: str) -> None:
            add_token(new_token)
            buffer.append(new_token)
            check_portrait()

        try:
            for chunk in output:
                if stop_event.is_set():  # <-- local event
                    broken = True
                    break

                if not chunk:
                    continue

                chunk_model = getattr(chunk, "model", None)

                if chunk_model:
                    response_models.add(chunk_model)

                tokens_to_process: list[str] = []
                choices = getattr(chunk, "choices", None)

                if choices:
                    delta = choices[0].delta

                    if hasattr(delta, "tool_calls") and delta.tool_calls:
                        if self.parse_tool_calls(delta, tool_calls_buffer):
                            has_tool_calls = True

                            if not tool_call_logged:
                                tool_call_logged = True
                                tool_count = self.models.next_debug_count("tool_call")

                                self.models.debug_print(
                                    f"tool call detected count={tool_count} "
                                    f"tab={tab_id} model={job.model} "
                                    f"iteration={iteration} nested={is_nested}"
                                )

                    if hasattr(delta, "reasoning_content") and delta.reasoning_content:
                        reasoning_tokens.append(delta.reasoning_content)

                        if args.show_thinking:
                            if not in_thinking_block:
                                in_thinking_block = True
                                tokens_to_process.append("<think>\n")

                            tokens_to_process.append(delta.reasoning_content)
                        else:
                            in_thinking_block = True

                    if hasattr(delta, "content") and delta.content:
                        if in_thinking_block:
                            in_thinking_block = False

                            if args.show_thinking:
                                tokens_to_process.append("\n</think>\n")

                        content = delta.content

                        if not args.show_thinking:
                            (
                                content,
                                in_literal_thinking_block,
                                literal_thinking_pending,
                            ) = self.filter_hidden_thinking(
                                content,
                                in_literal_thinking_block,
                                literal_thinking_pending,
                            )

                        if content:
                            tokens_to_process.append(content)

                    finish_reason = getattr(choices[0], "finish_reason", None)

                    if finish_reason == "length":
                        max_tokens_reached = True
                else:
                    continue

                for token in tokens_to_process:
                    if token:
                        if not first_content:
                            if not is_nested or clear_on_first_token:
                                if not job.background:
                                    app.root.after(
                                        0, lambda t=tab_id: display.remove_last_ai(t)
                                    )

                                    app.root.after(
                                        0,
                                        lambda t=tab_id, m=job.model, n=job.name_ai, a=job.avatar_ai, s=job.scroll: (
                                            display.prompt(
                                                "ai",
                                                tab_id=t,
                                                model=m,
                                                name_ai=n,
                                                avatar_ai=a,
                                                to_bottom=s,
                                            )
                                        ),
                                    )

                                    if job.scroll and job.scroll_anchor:
                                        app.root.after(
                                            0,
                                            lambda t=tab_id: display.set_scroll_anchor(
                                                t
                                            ),
                                        )

                            first_content = True
                            first_token_time = utils.now()

                        if token == "\n":
                            if not token_printed:
                                continue

                        c_token = token

                        if not token_printed:
                            c_token = token.lstrip()
                            token_printed = True

                        append_to_buffer(c_token)
                        now = utils.now()

                        if (now - buffer_date) >= args.delay:
                            print_buffer()
                            buffer_date = now

            if in_thinking_block and args.show_thinking:
                closing_tag = "\n</think>\n"
                append_to_buffer(closing_tag)

            if not args.show_thinking:
                remaining, in_literal_thinking_block, literal_thinking_pending = (
                    self.filter_hidden_thinking(
                        "",
                        in_literal_thinking_block,
                        literal_thinking_pending,
                        final=True,
                    )
                )

                if remaining:
                    append_to_buffer(remaining)

            if tool_calls_buffer and has_tool_calls and (not broken):
                self.models.debug_print(
                    f"tool calls complete tab={tab_id} model={job.model} "
                    f"iteration={iteration} nested={is_nested} "
                    f"calls={len(tool_calls_buffer)}"
                )

                first_content = self.handle_tool_calls_completion(
                    tool_calls_buffer,
                    job,
                    messages,
                    stop_event,
                    tokens,
                    reasoning_tokens,
                    iteration,
                    is_nested,
                    clear_on_first_token,
                    first_content,
                    response_models,
                    print_buffer,
                )
        except InternalServerError as e:
            if not tokens and not tool_calls_buffer:
                raise

            utils.error(e)

            if not job.background:
                app.root.after(
                    0,
                    lambda t=tab_id: display.print(
                        app.lang("model_overloaded"),
                        tab_id=t,
                    ),
                )

            broken = True
        except NotFoundError as e:
            if not tokens and not tool_calls_buffer:
                raise

            utils.error(e)

            if not job.background:
                app.root.after(
                    0,
                    lambda t=tab_id: display.print(
                        app.lang("model_not_found"),
                        tab_id=t,
                    ),
                )

            broken = True
        except RateLimitError as e:
            if not tokens and not tool_calls_buffer:
                raise

            utils.error(e)

            if not job.background:
                app.root.after(
                    0,
                    lambda t=tab_id: display.print(
                        app.lang("model_rate_limit"),
                        tab_id=t,
                    ),
                )

            broken = True
        except Timeout as e:
            if not tokens and not tool_calls_buffer:
                raise

            utils.error(e)

            if not job.background:
                app.root.after(
                    0,
                    lambda t=tab_id: display.print(
                        app.lang("model_timeout"),
                        tab_id=t,
                    ),
                )

            broken = True
        except BaseException as e:
            if not tokens and not tool_calls_buffer:
                raise

            utils.error(e)

            if not job.background:
                app.root.after(
                    0,
                    lambda t=tab_id, err=str(e): display.print(
                        f"Error: {err}",
                        tab_id=t,
                    ),
                )

            broken = True

        if not broken:
            print_buffer()

            if max_tokens_reached and (not job.background):
                app.root.after(
                    0,
                    lambda t=tab_id: display.print(
                        app.lang("model_max_tokens"), tab_id=t
                    ),
                )

        self.models.debug_print(
            f"process_stream end count={process_count} tab={tab_id} "
            f"iteration={iteration} nested={is_nested} tokens={len(tokens)} "
            f"tool_calls={len(tool_calls_buffer)} broken={broken}"
        )

        return "".join(tokens), first_token_time, response_models, len(tokens)

    def parse_tool_calls(self, delta: Any, tool_calls_buffer: ToolCallsBuffer) -> bool:
        has_new = False

        for tool_call in delta.tool_calls:
            index = getattr(tool_call, "index", None)
            str_index = str(index) if index is not None else "0"
            has_new = True

            if str_index not in tool_calls_buffer:
                tool_calls_buffer[str_index] = {
                    "id": "",
                    "type": "function",
                    "function": {"name": "", "arguments": ""},
                }

            if hasattr(tool_call, "id") and tool_call.id:
                tool_calls_buffer[str_index]["id"] = tool_call.id

            if hasattr(tool_call, "function") and tool_call.function:
                if hasattr(tool_call.function, "name") and tool_call.function.name:
                    current_name = tool_calls_buffer[str_index]["function"]["name"]
                    name_part = tool_call.function.name

                    if name_part.startswith(current_name):
                        tool_calls_buffer[str_index]["function"]["name"] = name_part
                    elif not current_name.endswith(name_part):
                        tool_calls_buffer[str_index]["function"]["name"] += name_part

                if (
                    hasattr(tool_call.function, "arguments")
                    and tool_call.function.arguments
                ):
                    tool_calls_buffer[str_index]["function"]["arguments"] += (
                        tool_call.function.arguments
                    )

        return has_new

    def handle_tool_calls_completion(
        self,
        tool_calls_buffer: ToolCallsBuffer,
        job: Job,
        messages: list[dict[str, Any]],
        stop_event: threading.Event,
        tokens: list[str],
        reasoning_tokens: list[str],
        iteration: int,
        is_nested: bool,
        clear_on_first_token: bool,
        first_content: bool,
        response_models: set[str],
        print_buffer: Any,
    ) -> bool:
        print_buffer()
        tab_id = job.tab_id

        if not first_content:
            if not is_nested or clear_on_first_token:
                desc = self.models.tools.describe_tool_calls_from_buffer(
                    tool_calls_buffer
                )

                if not desc:
                    desc = "Using tools..."

                app.root.after(0, lambda t=tab_id: display.remove_last_ai(t))

                app.root.after(
                    0,
                    lambda t=tab_id, m=job.model, n=job.name_ai, a=job.avatar_ai, s=job.scroll, txt=desc: (
                        display.prompt(
                            "ai",
                            text=txt,
                            tab_id=t,
                            model=m,
                            name_ai=n,
                            avatar_ai=a,
                            to_bottom=s,
                        )
                    ),
                )

                if job.scroll and job.scroll_anchor:
                    app.root.after(0, lambda t=tab_id: display.set_scroll_anchor(t))

        content_str = "".join(tokens)
        reasoning_str = "".join(reasoning_tokens)

        tool_response, tool_models, was_streamed = self.models.tools.handle_tool_calls(
            tool_calls_buffer,
            job,
            messages,
            stop_event,
            content=content_str,
            reasoning_content=reasoning_str,
            iteration=iteration,
            first_content=first_content,
            is_nested=is_nested,
            clear_on_first_token=clear_on_first_token,
        )

        response_models.update(tool_models)

        if tool_response:
            if not was_streamed:
                if not first_content:
                    if not is_nested or clear_on_first_token:
                        app.root.after(0, lambda t=tab_id: display.remove_last_ai(t))

                        app.root.after(
                            0,
                            lambda t=tab_id, m=job.model, n=job.name_ai, a=job.avatar_ai, s=job.scroll: (
                                display.prompt(
                                    "ai",
                                    tab_id=t,
                                    model=m,
                                    name_ai=n,
                                    avatar_ai=a,
                                    to_bottom=s,
                                )
                            ),
                        )

                    first_content = True
                elif (
                    content_str
                    and (not content_str[-1].isspace())
                    and (not tool_response[0].isspace())
                ):
                    tool_response = " " + tool_response

                app.root.after(
                    0,
                    lambda t=tab_id, txt=tool_response, s=job.scroll: display.insert(
                        txt,
                        tab_id=t,
                        to_bottom=s,
                    ),
                )
            else:
                first_content = True

            tokens.append(tool_response)
        elif not first_content:
            if not stop_event.is_set():
                if not is_nested or clear_on_first_token:
                    app.root.after(0, lambda t=tab_id: display.remove_last_ai(t))

                    app.root.after(
                        0,
                        lambda t=tab_id, m=job.model, n=job.name_ai, a=job.avatar_ai, s=job.scroll: (
                            display.prompt(
                                "ai",
                                tab_id=t,
                                model=m,
                                name_ai=n,
                                avatar_ai=a,
                                to_bottom=s,
                            )
                        ),
                    )

                first_content = True

        return first_content

    def stop_stream(self, tab_id: str | None = None, restarting: bool = False) -> None:
        if tab_id is None:
            tab_id = display.current_tab

        with self.models.lock:
            event = self.models.stop_events.get(tab_id)
            thread = self.models.stream_threads.get(tab_id)
            was_streaming = tab_id in self.models.streaming_tabs

        if event is not None:
            event.set()

        was_running = False

        if thread and thread.is_alive():
            was_running = True

            if args.model_feedback and (not args.quiet):
                display.print(app.lang("model_interrupted"))

            app.on_stop_requested()

        with self.models.lock:
            self.models.stop_events.pop(tab_id, None)
            self.models.stream_threads.pop(tab_id, None)
            self.models.streaming_tabs.discard(tab_id)
            self.models.stream_loading_tabs.discard(tab_id)

        if not restarting:
            self.models.end_generator(tab_id)

            if was_streaming or was_running:
                display.stream_ended(tab_id)
                app.on_stream_ended(tab_id)

    def stop_all_streams(self) -> None:
        with self.models.lock:
            events = list(self.models.stop_events.values())
            stream_threads = bool(self.models.stream_threads)
            streaming_tabs = list(self.models.streaming_tabs)
            self.models.streaming_tabs.clear()
            self.models.stream_loading_tabs.clear()
            self.models.stop_events.clear()
            self.models.stream_threads.clear()

        for event in events:
            event.set()

        for tab_id in list(self.models.generator_queues):
            self.models.end_generator(tab_id)

        if stream_threads:
            if args.model_feedback and (not args.quiet):
                display.print(app.lang("model_interrupted"))

            # Match stop_stream: update the stop button regardless of feedback.
            app.on_stop_requested()

        for tab_id in streaming_tabs:
            display.stream_ended(tab_id)
            app.on_stream_ended(tab_id)

    def stream(self, prompt: PromptArg, tab_id: str | None = None) -> None:
        if not tab_id:
            tab_id = display.current_tab

        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        if tabconvo.tab.mode == "ignore":
            return

        num_items = len(tabconvo.convo.items)

        if num_items >= args.max_items:
            display.print(
                app.lang("tab_limit"),
                tab_id=tab_id,
            )

            return

        model = prompt.get("model", "")
        all_models = self.models.get_models()

        if not all_models:
            return

        if model == "all":
            models = all_models
        elif isinstance(model, list):
            models = model
        elif model:
            models = [model]
        else:
            models = [all_models[0]]

        if not models:
            return

        filesctrl.add_system(config.system)
        filesctrl.add_fragments(config.fragments)
        filesctrl.add_parameters(config.parameters)
        filesctrl.add_characters(config.characters)
        filesctrl.add_avatar_user(config.avatar_user)
        filesctrl.add_avatar_ai(config.avatar_ai)
        filesctrl.add_name_user(config.name_user)
        filesctrl.add_name_ai(config.name_ai)

        for m in models:
            if modelcontrol.is_special(m):
                continue

            filesctrl.add_model(m)

        config.model_changed_by_user = False

        if len(models) == 1:
            job = Job(tab_id, prompt, models[0], multiple=False)
            self.models.use_model(job)
        else:
            for model in models:
                new_tab_id = display.make_tab(no_intro=True)
                job = Job(new_tab_id, prompt.copy(), model, multiple=True)
                self.models.use_model(job)

    def fix_text(self, text: str, model: str) -> str:
        import litellm

        # Removed in newer litellm versions, still disables it on older ones
        litellm.telemetry = False  # pyright: ignore[reportAttributeAccessIssue]

        litellm.drop_params = True
        litellm.suppress_debug_info = not args.debug_litellm

        if not text:
            return ""

        try:
            messages = [
                {
                    "role": "system",
                    "content": "Fix the spelling, grammar, and phrasing of the following text. Return ONLY the fixed text. Do not include quotes, explanations, or any other formatting. Use the same language as the provided text, not necessarily english.",
                },
                {"role": "user", "content": text},
            ]

            job = Job("", {"text": text}, model)

            if not self.models.get_api_keys(job, model, show_error=False):
                return ""

            gen_config = self.get_gen_config(messages, model, tab_id=None, job=job)
            gen_config["stream"] = False
            gen_config.pop("tools", None)
            gen_config.pop("tool_choice", None)
            response = litellm.completion(**gen_config)
            choices = getattr(response, "choices", None)

            if choices and choices[0]:
                message = choices[0].message
                content = getattr(message, "content", "")

                if content:
                    return content.strip()
        except Exception as e:
            utils.error(f"Fix text failed with {model}: {e}")

        return ""

    def generate_title(self, tab_id: str, job: Job, model: str) -> None:
        import litellm

        prompt = job.prompt_text.strip()

        if not prompt:
            return

        prompt = prompt[: self.models.max_title_prompt].strip()

        try:
            target_model = args.title_model if args.title_model else model
            models_to_try = [target_model]

            if job.fallbacks and not args.title_model:
                models_to_try.extend(
                    fb_model
                    for fb_model in self.models.get_models()
                    if fb_model != target_model
                )

            title_messages = [
                {
                    "role": "system",
                    "content": self.models.title_prompt,
                },
                {"role": "user", "content": prompt},
            ]

            def try_generate(current_model: str) -> bool:
                if not self.models.get_api_keys(job, current_model, show_error=False):
                    return False

                try:
                    gen_config = self.get_gen_config(
                        title_messages, current_model, tab_id=None, job=job
                    )

                    gen_config["stream"] = False
                    gen_config.pop("tools", None)
                    gen_config.pop("tool_choice", None)
                    response = litellm.completion(**gen_config)
                    choices = getattr(response, "choices", None)

                    if choices and choices[0]:
                        message = choices[0].message
                        content = getattr(message, "content", "")

                        if content:
                            title = content.strip().strip('"').strip("'")

                            if title:
                                app.root.after(
                                    0,
                                    lambda t=tab_id, txt=title: display.do_rename_tab(  # type: ignore
                                        t, txt, is_auto=True
                                    ),
                                )

                                return True
                except Exception as e:
                    utils.error(f"Title generation failed with {current_model}: {e}")

                return False

            for current_model in models_to_try:
                if try_generate(current_model):
                    return
        except Exception as e:
            utils.error(e)

    def get_gen_config(
        self,
        messages: list[dict[str, Any]],
        model: str,
        job: Job,
        tab_id: str | None = None,
    ) -> dict[str, Any]:
        gen_config = {
            "messages": messages,
            "stream": True,
            "temperature": job.temperature,
        }

        if job.seed >= 0:
            gen_config["seed"] = job.seed

        if job.max_tokens:
            gen_config["max_tokens"] = job.max_tokens

        custom_parameters = utils.parse_toml(job.parameters)

        if custom_parameters:
            gen_config.update(custom_parameters)

        gen_config["tool_choice"] = "auto"
        tools = self.models.tools.get_enabled_tools(job)

        if tools:
            gen_config["tools"] = tools
        else:
            del gen_config["tool_choice"]

        provider = self.models.get_provider(model)

        if self.models.model_is_openrouter(model):
            gen_config["model"] = model
        elif self.models.model_is_custom(model):
            if "::" in model:
                if model.endswith(".gguf"):
                    model = model.removesuffix(".gguf")

                base_part, specific_model = model.split("::", 1)
                api_base = base_part.rstrip("/")

                if not api_base.endswith("/v1"):
                    api_base += "/v1"

                actual_model = specific_model.strip()
                custom_key = self.models.get_custom_key(api_base)
            else:
                api_base = model.rstrip("/")
                actual_model = "custom"
                fetch_base = api_base

                if not fetch_base.endswith("/v1"):
                    fetch_base += "/v1"

                api_base = fetch_base
                custom_key = self.models.get_custom_key(fetch_base)

                try:
                    headers = {}

                    if custom_key != "dummy":
                        headers["Authorization"] = f"Bearer {custom_key}"

                    resp = requests.get(
                        f"{fetch_base}/models", timeout=3, headers=headers
                    )

                    if resp.status_code == 200:
                        data = resp.json()

                        if "data" in data and len(data["data"]) > 0:
                            actual_model = data["data"][0].get("id", "custom")
                except Exception as e:
                    utils.error(f"Failed to fetch models from custom endpoint: {e}")

            gen_config["model"] = f"openai/{actual_model}"
            gen_config["api_base"] = api_base
            gen_config["api_key"] = custom_key
            gen_config.pop("tools", None)
            gen_config.pop("tool_choice", None)
        else:
            gen_config["model"] = f"{provider}/{model}"

        if self.models.model_is_kimi(model):
            gen_config.pop("temperature", None)

        return gen_config

    def prompt(self, text: str, tab_id: str | None = None) -> None:
        self.stream({"text": text}, tab_id=tab_id)

    def clean_response(self, res: str) -> str:
        res = res.strip()
        tag = "</think>"
        idx = res.find(tag)

        if idx == -1:
            return res

        end = idx + len(tag)
        before = res[:end]
        after = res[end:].strip()

        if after:
            return f"{before}\n\n{after}"

        return before

    def calculate_tokens_per_second(
        self, text: str, duration: float, model: str
    ) -> float | None:
        if (not text) or (duration <= 0):
            return None

        tokens = self.count_tokens(text, model)

        if not tokens:
            return None

        try:
            return round(tokens / duration, 2)
        except BaseException:
            return None

    def count_tokens(self, text: str, model: str) -> int | None:
        import tiktoken

        if not text:
            return None

        try:
            encoder = tiktoken.encoding_for_model(model)
            return len(encoder.encode(text))
        except BaseException:
            pass

        try:
            return len(text.split())
        except BaseException:
            return None

    def filter_hidden_thinking(
        self,
        content: str,
        in_block: bool,
        pending: str,
        final: bool = False,
    ) -> tuple[str, bool, str]:
        open_tag = "<think>"
        close_tag = "</think>"
        data = pending + content
        visible = []
        pending = ""

        while data:
            tag = close_tag if in_block else open_tag
            index = data.find(tag)

            if index >= 0:
                if not in_block:
                    visible.append(data[:index])

                data = data[index + len(tag) :]
                in_block = not in_block
                continue

            prefix_length = 0

            if not final:
                max_prefix = min(len(data), len(tag) - 1)

                for length in range(max_prefix, 0, -1):
                    if tag.startswith(data[-length:]):
                        prefix_length = length
                        break

            if prefix_length:
                body = data[:-prefix_length]
                pending = data[-prefix_length:]
            else:
                body = data

            if not in_block:
                visible.append(body)

            break

        return "".join(visible), in_block, pending

    def simulate_stream(self, tab_id: str | None = None, seed: Any = None) -> None:
        if not tab_id:
            tab_id = display.current_tab

        tabconvo = display.get_tab_convo(tab_id)

        if not tabconvo:
            return

        if seed is None:
            seed = random.randint(0, 9999)

        items = list(tabconvo.convo.items)
        display.reset_tab(tabconvo.tab)

        if args.debug:
            utils.msg(f"Stream simulation seed: {seed}")

        if not args.auto_bottom:
            display.disable_auto_bottom(tabconvo.tab.tab_id)

        def stream_thread() -> None:
            rng = random.Random(str(seed))

            for item in items:
                has_user = bool(item.user) or bool(item.files)

                if has_user:
                    if item.show_prompt:
                        app.root.after(
                            0,
                            lambda u=item.user, t=tabconvo.tab.tab_id, f=item.files, m=item.model: (
                                display.prompt(
                                    "user",
                                    u,
                                    tab_id=t,
                                    to_bottom=True,
                                    files=f,
                                    model=m,
                                )
                            ),
                        )

                if item.ai or (not has_user):
                    app.root.after(
                        0,
                        lambda t=tabconvo.tab.tab_id, m=item.model, n=item.name_ai, a=item.avatar_ai: (
                            display.prompt(
                                "ai",
                                "",
                                tab_id=t,
                                to_bottom=True,
                                model=m,
                                name_ai=n,
                                avatar_ai=a,
                            )
                        ),
                    )

                    time.sleep(0.05)
                    text_length = len(item.ai)
                    current_idx = 0
                    last_format = 0.0

                    while current_idx < text_length:
                        token_length = rng.randint(3, 12)
                        token = item.ai[current_idx : current_idx + token_length]

                        app.root.after(
                            0,
                            lambda tk=token, t=tabconvo.tab.tab_id: display.insert(
                                tk, tab_id=t, to_bottom=True
                            ),
                        )

                        if args.format_streaming:
                            now = utils.now()

                            if (now - last_format) >= args.delay:
                                t = tabconvo.tab.tab_id

                                app.root.after(
                                    0,
                                    lambda t=t: display.format_streaming(t, force=True),
                                )

                                last_format = now

                        current_idx += token_length
                        time.sleep(rng.uniform(0.005, 0.03))

                app.root.after(0, lambda t=tabconvo.tab.tab_id: display.format_text(t))
                time.sleep(0.1)

            def final_action(t: str) -> None:
                display.enable_auto_bottom(t)
                display.check_scroll_buttons(t)

            app.root.after(0, lambda t=tabconvo.tab.tab_id: final_action(t))

        threading.Thread(target=stream_thread, daemon=True).start()
