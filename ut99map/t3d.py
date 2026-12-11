"""Lossless T3D (Unreal Text) parser/writer.

The file is kept as a tree of blocks whose items are either raw text lines or child blocks, so
`write()` of an unmodified document reproduces the input byte for byte (line endings included).
Edits go through Actor helpers that rewrite only the lines they touch.
"""
import re
from dataclasses import dataclass, field
from pathlib import Path

_BEGIN = re.compile(r"^\s*Begin\s+(\w+)(.*)$")
_END = re.compile(r"^\s*End\s+(\w+)\s*$")
_ATTR = re.compile(r"(\w+)=(\S+)")
_PROP = re.compile(r"^(\s*)([A-Za-z_]\w*(?:\(\d+\))?)=(.*?)(\r?\n?)$")
_VEC = re.compile(r"([+-]?\d+(?:\.\d+)?)")


@dataclass
class Block:
    kind: str
    header: str
    items: list = field(default_factory=list)   # str lines or Block
    footer: str = ""

    @property
    def attrs(self) -> dict:
        m = _BEGIN.match(self.header)
        return dict(_ATTR.findall(m.group(2))) if m else {}

    def children(self, kind=None):
        return [b for b in self.items if isinstance(b, Block) and (kind is None or b.kind == kind)]

    def walk(self):
        yield self
        for b in self.children():
            yield from b.walk()

    def text(self) -> str:
        out = [self.header]
        for it in self.items:
            out.append(it.text() if isinstance(it, Block) else it)
        out.append(self.footer)
        return "".join(out)


class Actor:
    """View over a `Begin Actor` block."""

    def __init__(self, block: Block):
        self.block = block

    @property
    def cls(self) -> str:
        return self.block.attrs.get("Class", "")

    @property
    def name(self) -> str:
        return self.block.attrs.get("Name", "")

    def props(self) -> dict:
        """Direct property lines as {key: raw value}. Quotes are kept off string values."""
        out = {}
        for it in self.block.items:
            if isinstance(it, str):
                m = _PROP.match(it)
                if m:
                    v = m.group(3)
                    if len(v) >= 2 and v[0] == v[-1] == '"':
                        v = v[1:-1]
                    out[m.group(2)] = v
        return out

    def get(self, key, default=None):
        return self.props().get(key, default)

    def vector(self, key="Location"):
        """(x, y, z) of a vector property; missing components are 0; None if absent."""
        raw = self.get(key)
        if raw is None:
            return None if key != "Location" else (0.0, 0.0, 0.0)
        vals = {}
        for comp in ("X", "Y", "Z"):
            m = re.search(rf"\b{comp}=([+-]?\d+(?:\.\d+)?)", raw)
            vals[comp] = float(m.group(1)) if m else 0.0
        return (vals["X"], vals["Y"], vals["Z"])

    def set_class(self, new_cls: str):
        h = self.block.header
        self.block.header = re.sub(r"Class=\S+", f"Class={new_cls}", h, count=1)

    def set_prop(self, key, raw_value):
        """Set (or add) a direct property line, keeping indentation and line ending."""
        items = self.block.items
        for n, it in enumerate(items):
            if isinstance(it, str):
                m = _PROP.match(it)
                if m and m.group(2) == key:
                    items[n] = f"{m.group(1)}{key}={raw_value}{m.group(4)}"
                    return
        eol = "\r\n" if self.block.header.endswith("\r\n") else "\n"
        items.insert(0, f"     {key}={raw_value}{eol}")

    def drop_props(self, keep) -> list[str]:
        """Remove direct property lines whose key is not in `keep`; return removed keys."""
        removed, kept = [], []
        keep_l = {k.lower() for k in keep}
        for it in self.block.items:
            if isinstance(it, str):
                m = _PROP.match(it)
                if m and m.group(2).split("(")[0].lower() not in keep_l:
                    removed.append(m.group(2))
                    continue
            kept.append(it)
        self.block.items = kept
        return removed

    def polygons(self):
        """Yield lists of (x, y, z) vertices for each polygon of the actor's brush."""
        for b in self.block.walk():
            if b.kind == "Polygon":
                verts = []
                for it in b.items:
                    if isinstance(it, str) and it.strip().startswith("Vertex"):
                        nums = _VEC.findall(it.strip()[6:])
                        if len(nums) >= 3:
                            verts.append(tuple(float(x) for x in nums[:3]))
                yield verts


class T3D:
    def __init__(self, preamble: list, roots: list, trailer: list):
        self.preamble, self.roots, self.trailer = preamble, roots, trailer

    @classmethod
    def parse(cls, text: str) -> "T3D":
        lines = text.splitlines(keepends=True)
        preamble, roots, stack = [], [], []
        trailer = []
        for ln in lines:
            mb = _BEGIN.match(ln)
            me = _END.match(ln)
            if mb:
                blk = Block(mb.group(1), ln)
                (stack[-1].items if stack else roots).append(blk)
                stack.append(blk)
            elif me and stack and me.group(1) == stack[-1].kind:
                stack.pop().footer = ln
            elif stack:
                stack[-1].items.append(ln)
            elif roots:
                trailer.append(ln)
            else:
                preamble.append(ln)
        if stack:
            raise ValueError(f"unterminated block: {stack[-1].header.strip()}")
        return cls(preamble, roots, trailer)

    @classmethod
    def load(cls, path) -> "T3D":
        with open(path, "r", encoding="latin-1", newline="") as f:
            return cls.parse(f.read())

    def text(self) -> str:
        return "".join(self.preamble) + "".join(b.text() for b in self.roots) + "".join(self.trailer)

    def save(self, path):
        with open(path, "w", encoding="latin-1", newline="") as f:
            f.write(self.text())

    @property
    def map_block(self) -> Block:
        for b in self.roots:
            if b.kind == "Map":
                return b
        raise ValueError("no 'Begin Map' block")

    def actors(self) -> list[Actor]:
        return [Actor(b) for b in self.map_block.children("Actor")]

    def remove_actor(self, actor: Actor):
        self.map_block.items.remove(actor.block)

    def add_actor_text(self, text: str):
        """Append actor blocks (T3D text) before 'End Map'."""
        frag = T3D.parse(text)
        blocks = frag.roots
        if len(blocks) == 1 and blocks[0].kind == "Map":
            blocks = blocks[0].children("Actor")
        self.map_block.items.extend(blocks)


def actor_block_text(cls_name, name, location, props=None, eol="\r\n") -> str:
    x, y, z = location
    lines = [f"Begin Actor Class={cls_name} Name={name}",
             f"     Location=(X={x:.6f},Y={y:.6f},Z={z:.6f})"]
    for k, v in (props or {}).items():
        lines.append(f"     {k}={v}")
    lines.append("End Actor")
    return eol.join(lines) + eol
