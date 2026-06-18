import os
import re

langs_dir = '/mnt/struct_1/code/meltdown/meltdown/langs/'

for filename in os.listdir(langs_dir):
    if filename.endswith('.py') and filename not in ('__init__.py', 'language.py'):
        path = os.path.join(langs_dir, filename)
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Remove arg_locket_prompt
        # It's usually self.arg_locket_prompt = """...""" or similar
        content = re.sub(r'^[ \t]*self\.arg_locket_prompt\s*=\s*(?:"""""|"""|"|\')(?:.|\n)*?(?:"""""|"""|"|\')\n', '', content, flags=re.MULTILINE)
        
        # Remove arg_image_prompt
        content = re.sub(r'^[ \t]*self\.arg_image_prompt\s*=.*?\n', '', content, flags=re.MULTILINE)
        
        # Remove arg_summarize_prompt
        content = re.sub(r'^[ \t]*self\.arg_summarize_prompt\s*=.*?\n', '', content, flags=re.MULTILINE)
        
        # Move self.tip_fix
        # Match the self.tip_fix assignment
        m = re.search(r'^([ \t]*self\.tip_fix\s*=\s*(?:"""""|"""|"|\').*?(?:"""""|"""|"|\'))\n', content, flags=re.MULTILINE)
        if m:
            tip_fix_line = m.group(1) + '\n'
            # Remove it from its current position
            content = content[:m.start()] + content[m.end():]
            
            # Find the end of tips
            # We will insert it just before the final method or just at the end of __init__
            # A safe way: find the last self.tip_... assignment
            tip_matches = list(re.finditer(r'^[ \t]*self\.tip_[a-zA-Z0-9_]+\s*=.*\n', content, flags=re.MULTILINE))
            if tip_matches:
                last_tip = tip_matches[-1]
                content = content[:last_tip.end()] + tip_fix_line + content[last_tip.end():]
            else:
                # Fallback, just append to the file (though this is not good)
                pass
                
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)

print("Done!")
