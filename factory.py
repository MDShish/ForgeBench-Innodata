"""ForgeBench: deterministic, repository-grounded Click task factory."""
import argparse, pathlib, subprocess, sys, json, hashlib
P=pathlib.Path
BASE="1d038f270701498433cb432f54db89f95f07a845"
URL="https://github.com/pallets/click.git"
SPECS=[
("delimited_choice","DelimitedChoice","Add a Click ParamType accepting choices, separator and case_sensitive. Trim tokens, preserve order and duplicates, return canonical tuple, reject empty or unknown tokens.",'''import click
class DelimitedChoice(click.ParamType):
    name="delimited-choice"
    def __init__(self,choices,separator=",",case_sensitive=True):
        self.sep=separator; self.case=case_sensitive; choices=tuple(choices)
        self.lookup={self.key(x):x for x in choices}
        if not separator or len(self.lookup)!=len(choices): raise ValueError("ambiguous choices")
    def key(self,x): return x if self.case else x.casefold()
    def convert(self,value,param,ctx):
        if not isinstance(value,str): self.fail("expected text",param,ctx)
        tokens=[x.strip() for x in value.split(self.sep)]
        if any(not x or self.key(x) not in self.lookup for x in tokens): self.fail("invalid choice",param,ctx)
        return tuple(self.lookup[self.key(x)] for x in tokens)
''','''import click, pytest
from click.delimited_choice import DelimitedChoice
def test_feature():
    t=DelimitedChoice(["Red","Blue"],case_sensitive=False)
    assert t.convert("blue, RED,blue",None,None)==("Blue","Red","Blue")
    with pytest.raises(click.BadParameter): t.convert("red,,blue",None,None)
'''),
("alias_group","AliasGroup","Extend click.Group with add_alias(alias,target), dispatch aliases to canonical commands, reject collisions and unknown targets; list canonical commands once.",'''import click
class AliasGroup(click.Group):
    def __init__(self,*a,**kw):
        super().__init__(*a,**kw); self.aliases={}
    def add_alias(self,alias,target):
        if not alias or alias in self.commands or alias in self.aliases or target not in self.commands: raise ValueError("invalid alias")
        self.aliases[alias]=target
    def add_command(self,cmd,name=None):
        if (name or cmd.name) in getattr(self,"aliases",{}): raise ValueError("alias collision")
        super().add_command(cmd,name)
    def get_command(self,ctx,cmd_name):
        return super().get_command(ctx,self.aliases.get(cmd_name,cmd_name))
''','''import click, pytest
from click.testing import CliRunner
from click.alias_group import AliasGroup
def test_feature():
    @click.group(cls=AliasGroup)
    def cli(): pass
    @cli.command()
    def deploy(): click.echo("deployed")
    cli.add_alias("d","deploy")
    assert CliRunner().invoke(cli,["d"]).output=="deployed\\n"
    assert cli.list_commands(click.Context(cli))==["deploy"]
    with pytest.raises(ValueError): cli.add_alias("d","deploy")
'''),
("dependent_command","DependentCommand","Extend click.Command with requires mapping. Explicit CLI or environment trigger requires explicitly supplied dependent parameter; defaults do not count. Raise UsageError before callback.",'''import click
from click.core import ParameterSource
class DependentCommand(click.Command):
    def __init__(self,*a,requires=None,**kw):
        super().__init__(*a,**kw); self.requires=dict(requires or {})
    def invoke(self,ctx):
        explicit={ParameterSource.COMMANDLINE,ParameterSource.ENVIRONMENT}
        for trigger,required in self.requires.items():
            if ctx.get_parameter_source(trigger) in explicit and ctx.get_parameter_source(required) not in explicit:
                raise click.UsageError(f"{trigger} requires {required}",ctx)
        return super().invoke(ctx)
''','''import click
from click.testing import CliRunner
from click.dependent_command import DependentCommand
def test_feature():
    @click.command(cls=DependentCommand,requires={"publish":"token"})
    @click.option("--publish",is_flag=True)
    @click.option("--token",default="default",envvar="TOKEN")
    def cmd(publish,token): click.echo("ran")
    r=CliRunner()
    assert r.invoke(cmd,["--publish"]).exit_code==2
    assert r.invoke(cmd,["--publish"],env={"TOKEN":"x"}).exit_code==0
'''),
("table_output","format_table","Return aligned header, separator and rows with two spaces between columns, no final newline or trailing spaces. Convert values to strings and reject ragged rows, empty headers or multiline values.",'''def format_table(headers,rows):
    headers=tuple(map(str,headers)); rows=[tuple(map(str,r)) for r in rows]
    if not headers or any(len(r)!=len(headers) for r in rows): raise ValueError("invalid columns")
    values=[headers,*rows]
    if any("\\n" in s or "\\r" in s for r in values for s in r): raise ValueError("multiline value")
    widths=[max(len(r[i]) for r in values) for i in range(len(headers))]
    def line(r): return "  ".join(s.ljust(w) for s,w in zip(r,widths)).rstrip()
    return "\\n".join([line(headers),line(["-"*w for w in widths]),*(line(r) for r in rows)])
''','''import pytest
from click.table_output import format_table
def test_feature():
    assert format_table(["Name","N"],[("Alice",2),("B",100)])=="Name   N\\n-----  ---\\nAlice  2\\nB      100"
    with pytest.raises(ValueError): format_table(["a","b"],[["a"]])
'''),
("response_file","ResponseFileCommand","Extend click.Command to expand @path UTF-8 response files using POSIX shlex with comments before parsing. @@ escapes a literal @; reject nested references and malformed files with UsageError.",'''import pathlib, shlex, click
class ResponseFileCommand(click.Command):
    def parse_args(self,ctx,args):
        expanded=[]
        for arg in args:
            if arg.startswith("@@"): expanded.append(arg[1:]); continue
            if not arg.startswith("@"): expanded.append(arg); continue
            try:
                tokens=shlex.split(pathlib.Path(arg[1:]).read_text(encoding="utf-8"),comments=True)
                for token in tokens:
                    if token.startswith("@@"): expanded.append(token[1:])
                    elif token.startswith("@"): raise ValueError("nested response file")
                    else: expanded.append(token)
            except (OSError,UnicodeError,ValueError) as e: raise click.UsageError(f"response file: {e}",ctx) from e
        return super().parse_args(ctx,expanded)
''','''import click
from click.testing import CliRunner
from click.response_file import ResponseFileCommand
def test_feature(tmp_path):
    @click.command(cls=ResponseFileCommand)
    @click.option("--name")
    @click.argument("args",nargs=-1)
    def cmd(name,args): click.echo(str(name)+":"+ ",".join(args))
    f=tmp_path/"args"; f.write_text('--name "Ada Lovelace" # comment\\n@@literal x')
    r=CliRunner().invoke(cmd,["@"+str(f),"@@tail"])
    assert (r.exit_code,r.output)==(0,"Ada Lovelace:@literal,x,@tail\\n")
    f.write_text("@nested")
    assert CliRunner().invoke(cmd,["@"+str(f)]).exit_code==2
''')]
def put(p,s):
    p.parent.mkdir(parents=True,exist_ok=True); p.write_text(s,encoding="utf-8")
    if p.suffix==".sh": p.chmod(0o755)
def main():
    p=argparse.ArgumentParser(); p.add_argument("--repo",type=P); p.add_argument("--draft",action="store_true"); p.add_argument("--out",type=P,default=P("tasks")); a=p.parse_args()
    if not a.draft:
        if not a.repo: p.error("--repo required")
        def git(*x): return subprocess.check_output(["git","-C",str(a.repo),*x],text=True).strip()
        if git("rev-parse","HEAD")!=BASE or git("status","--porcelain"): p.error("wrong or dirty baseline")
        for module,*_ in SPECS:
            if (a.repo/"src/click"/(module+".py")).exists(): p.error("feature already exists")
        subprocess.run([sys.executable,"-m","pytest","-q"],cwd=a.repo,check=True)
    manifest=[]
    for module,api,req,code,test in SPECS:
        slug=module.replace("_","-"); d=a.out/slug; path="src/click/"+module+".py"
        put(d/"instruction.md",f"# {api}\n\n{req}\n\nImplement in {path}. Preserve upstream behavior. Work in /app.\n")
        lines=code.splitlines()
        patch=f"diff --git a/{path} b/{path}\nnew file mode 100644\n--- /dev/null\n+++ b/{path}\n@@ -0,0 +1,{len(lines)} @@\n"+"".join("+"+x+"\n" for x in lines)
        put(d/"solution/feature.patch",patch)
        put(d/"solution/solve.sh","#!/bin/bash\nset -e\ncd /app\ngit apply /solution/feature.patch\n")
        put(d/"tests/test_feature.py",test)
        put(d/"tests/fail_to_pass.json",json.dumps(["test_feature.py::test_feature"]))
        put(d/"tests/pass_to_pass.json",json.dumps(["tests/ (full upstream suite)"]))
        put(d/"tests/test.sh",'''#!/bin/bash
cd /app
mkdir -p /logs/verifier
python -m pytest -q tests > /logs/verifier/regression.log 2>&1
reg=$?
python -m pytest -q /tests/test_feature.py > /logs/verifier/feature.log 2>&1
feat=$?
if [ "$reg" = 0 ] && [ "$feat" = 0 ]; then echo 1.0; else echo 0.0; fi > /logs/verifier/reward.txt
''')
        put(d/"environment/Dockerfile",f"FROM python:3.12-slim\nRUN apt-get update && apt-get install -y git\nWORKDIR /app\nRUN git clone {URL} . && git checkout --detach {BASE} && pip install -e . pytest\nRUN python -m pytest -q\n")
        put(d/"task.toml",f'''version = "1.0"
[metadata]
name = "{slug}"
repository = "{URL}"
base_commit = "{BASE}"
license = "BSD-3-Clause"
[verifier]
timeout_sec = 300.0
[agent]
timeout_sec = 600.0
[environment]
build_timeout_sec = 600.0
cpus = 2
memory_mb = 2048
storage_mb = 10240
''')
        manifest.append({"task":slug,"base_commit":BASE,"patch_sha256":hashlib.sha256(patch.encode()).hexdigest()})
    put(a.out/"manifest.json",json.dumps(manifest,indent=2))
if __name__=="__main__": main()
