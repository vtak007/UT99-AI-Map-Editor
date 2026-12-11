"""Reader for Unreal Engine 1 package files (.unr .u .utx .uax .umx).

Reads the header, name table, import table and export table only (no object data), which is
enough to list a map's dependencies and its actor classes without UnrealEd. Also supports one
surgical binary patch: re-pointing class imports to another package (see `repoint_imports`).
"""
import collections
import struct
import uuid
from dataclasses import dataclass, field
from pathlib import Path

SIGNATURE = 0x9E2A83C1


@dataclass
class Import:
    class_package: str
    class_name: str
    package_ref: int        # object ref of the outer (0 = top level)
    object_name: str
    package_field_offset: int   # file offset of the int32 package_ref (for patching)


@dataclass
class Export:
    class_ref: int
    super_ref: int
    package_ref: int
    object_name: str
    flags: int
    serial_size: int
    serial_offset: int


@dataclass
class Package:
    path: Path
    version: int
    licensee: int
    flags: int
    guid: str | None
    guid_offset: int | None
    names: list = field(default_factory=list)
    name_flags: list = field(default_factory=list)
    imports: list = field(default_factory=list)
    exports: list = field(default_factory=list)

    # ---- object references: >0 export (i-1), <0 import (-i-1), 0 none ----
    def ref_name(self, ref: int) -> str:
        if ref > 0:
            return self.exports[ref - 1].object_name
        if ref < 0:
            return self.imports[-ref - 1].object_name
        return "None"

    def ref_path(self, ref: int) -> str:
        """Full dotted path of an object reference, e.g. 'Botpack.Ripper'."""
        parts = []
        while ref != 0:
            if ref > 0:
                e = self.exports[ref - 1]
                parts.append(e.object_name)
                ref = e.package_ref
            else:
                i = self.imports[-ref - 1]
                parts.append(i.object_name)
                ref = i.package_ref
        return ".".join(reversed(parts))

    def import_top_package(self, idx: int) -> str:
        imp = self.imports[idx]
        ref = -idx - 1
        while imp.package_ref != 0:
            ref = imp.package_ref
            if ref > 0:     # import whose outer is an export: treat as local
                return self.path.stem
            imp = self.imports[-ref - 1]
        return imp.object_name

    def export_class(self, e: Export) -> tuple[str, str]:
        """(package, class) of an export. Class objects themselves are ('Core', 'Class')."""
        if e.class_ref == 0:
            return ("Core", "Class")
        if e.class_ref < 0:
            idx = -e.class_ref - 1
            return (self.import_top_package(idx), self.imports[idx].object_name)
        return (self.path.stem, self.exports[e.class_ref - 1].object_name)

    def top_level_packages(self) -> list[str]:
        return sorted({i.object_name for i in self.imports
                       if i.package_ref == 0 and i.class_name == "Package"}, key=str.lower)

    def imported_classes(self) -> list[tuple[str, str, int]]:
        """(top package, class name, import index) for every imported Class."""
        out = []
        for n, i in enumerate(self.imports):
            if i.class_name == "Class":
                out.append((self.import_top_package(n), i.object_name, n))
        return out

    def class_histogram(self) -> collections.Counter:
        return collections.Counter(self.export_class(e) for e in self.exports)

    def embedded(self) -> collections.Counter:
        """Assets stored inside the map itself (MyLevel textures, sounds, script classes).

        These are lost if the map is rebuilt from a full T3D export, so they decide the repair
        route."""
        kinds = {"Texture", "FireTexture", "WaterTexture", "WaveTexture", "WetTexture",
                 "IceTexture", "FractalTexture", "ScriptedTexture", "Sound", "Music", "Class",
                 "Mesh", "LodMesh", "Palette"}
        c = collections.Counter()
        for e in self.exports:
            pkg, cls = self.export_class(e)
            if cls in kinds and cls != "Palette":
                c[cls] += 1
        return c


def _ci(d: bytes, p: int):
    """Read an Unreal compact index at p; return (value, new_p)."""
    b = d[p]
    p += 1
    neg = b & 0x80
    v = b & 0x3F
    if b & 0x40:
        shift = 6
        while True:
            b = d[p]
            p += 1
            v |= (b & 0x7F) << shift
            shift += 7
            if not b & 0x80:
                break
    return (-v if neg else v), p


def read_package(path) -> Package:
    path = Path(path)
    d = path.read_bytes()
    (sig, ver, lic, flags, nc, no, ec, eo, ic, io) = struct.unpack_from("<IHHIIIIIII", d, 0)
    if sig != SIGNATURE:
        raise ValueError(f"{path.name}: not an Unreal package")
    guid = guid_off = None
    if ver >= 68:
        guid_off = 36
    else:   # older packages: the current GUID is the last entry of the heritage table
        hc, ho = struct.unpack_from("<II", d, 36)
        if hc:
            guid_off = ho + 16 * (hc - 1)
    if guid_off is not None:
        guid = d[guid_off:guid_off + 16].hex().upper()
    pkg = Package(path, ver, lic, flags, guid, guid_off)

    p = no
    for _ in range(nc):
        if ver >= 64:
            ln, p = _ci(d, p)
            s = d[p:p + ln]
            p += ln
        else:
            end = d.index(b"\0", p)
            s = d[p:end + 1]
            p = end + 1
        pkg.names.append(s.rstrip(b"\0").decode("latin-1"))
        pkg.name_flags.append(struct.unpack_from("<I", d, p)[0])
        p += 4

    p = io
    for _ in range(ic):
        cp, p = _ci(d, p)
        cn, p = _ci(d, p)
        pf_off = p
        pk = struct.unpack_from("<i", d, p)[0]
        p += 4
        on, p = _ci(d, p)
        pkg.imports.append(Import(pkg.names[cp], pkg.names[cn], pk, pkg.names[on], pf_off))

    p = eo
    for _ in range(ec):
        cl, p = _ci(d, p)
        su, p = _ci(d, p)
        pk = struct.unpack_from("<i", d, p)[0]
        p += 4
        on, p = _ci(d, p)
        fl = struct.unpack_from("<I", d, p)[0]
        p += 4
        sz, p = _ci(d, p)
        off = 0
        if sz > 0:
            off, p = _ci(d, p)
        pkg.exports.append(Export(cl, su, pk, pkg.names[on], fl, sz, off))
    return pkg


def _write_ci(v: int) -> bytes:
    neg = v < 0
    v = abs(v)
    first = (0x80 if neg else 0) | (v & 0x3F)
    v >>= 6
    out = []
    if v:
        first |= 0x40
    out.append(first)
    while v:
        b = v & 0x7F
        v >>= 7
        if v:
            b |= 0x80
        out.append(b)
    return bytes(out)


def patch_class_imports(src, dst, moves: dict[int, str], new_guid: bool = True) -> str | None:
    """Copy src to dst, moving class imports to another top-level package.

    `moves` maps import index -> package name. If the map does not import that package yet, a
    Package import (and its name) is added: the name and import tables are re-written at the
    end of the file and the header offsets updated; existing indices and all object data stay
    where they are. A new GUID is written so clients never confuse the patched map with a
    cached copy of the original. Returns the new GUID.
    """
    pkg = read_package(src)
    data = bytearray(Path(src).read_bytes())
    names = list(pkg.names)
    imports = [[i.class_package, i.class_name, i.package_ref, i.object_name] for i in pkg.imports]

    def name_index(n):
        for k, existing in enumerate(names):
            if existing.lower() == n.lower():
                return k
        names.append(n)
        return len(names) - 1

    added = False
    for idx, target in moves.items():
        ref = package_import_ref(pkg, target)
        if ref is None:
            for k, imp in enumerate(imports):
                if imp[2] == 0 and imp[1] == "Package" and imp[3].lower() == target.lower():
                    ref = -k - 1
        if ref is None:
            imports.append(["Core", "Package", 0, target])
            ref = -len(imports)
            added = True
        imports[idx][2] = ref

    if not added:   # in-place: package fields are fixed-size int32
        for idx in moves:
            struct.pack_into("<i", data, pkg.imports[idx].package_field_offset, imports[idx][2])
    else:
        for imp in imports:
            for n in (imp[0], imp[1], imp[3]):
                name_index(n)
        name_off = len(data)
        # keep each existing name's flags; new names copy the flags of an existing import name
        default_flags = pkg.name_flags[pkg.names.index(pkg.imports[0].object_name)] if pkg.imports else 0x00070010
        flags_of = {n: (pkg.name_flags[k] if k < len(pkg.names) else default_flags)
                    for k, n in enumerate(names)}
        for n in names:
            raw = n.encode("latin-1") + b"\0"
            if pkg.version >= 64:
                data += _write_ci(len(raw))
            data += raw + struct.pack("<I", flags_of[n])
        imp_off = len(data)
        for cp, cn, pr, on in imports:
            data += _write_ci(name_index(cp)) + _write_ci(name_index(cn))
            data += struct.pack("<i", pr) + _write_ci(name_index(on))
        struct.pack_into("<II", data, 12, len(names), name_off)
        struct.pack_into("<II", data, 28, len(imports), imp_off)

    guid = None
    if new_guid and pkg.guid_offset is not None:
        g = uuid.uuid4().bytes
        data[pkg.guid_offset:pkg.guid_offset + 16] = g
        guid = g.hex().upper()
    Path(dst).write_bytes(bytes(data))
    return guid


def package_import_ref(pkg: Package, package_name: str) -> int | None:
    """Object ref of the top-level Package import `package_name`, if the map imports it."""
    for n, i in enumerate(pkg.imports):
        if (i.package_ref == 0 and i.class_name == "Package"
                and i.object_name.lower() == package_name.lower()):
            return -n - 1
    return None
