# T3D (Unreal Text) notes

Produced by `ut99map export` (= `ucc batchexport <map> Level t3d <dir>`), or in UnrealEd with
File > Export. ANSI text, CRLF line endings. `ut99map.t3d` reads and writes it losslessly
(round trip is byte-identical; covered by the tests).

```
Begin Map
Begin Actor Class=LevelInfo Name=LevelInfo0
     Title="Deck16]["
     ...
End Actor
Begin Actor Class=Brush Name=Brush23
     CsgOper=CSG_Subtract            (absent = default for the class)
     Location=(X=896.000000,Y=1656.000000,Z=-336.000000)
     Rotation=(Yaw=-16384,Roll=32768)
    Begin Brush Name=Brush
       Begin PolyList
          Begin Polygon Item=OUTSIDE Link=0
             Origin   -00136.000000,-00064.000000,+00008.000000
             Normal   ...
             TextureU ...
             TextureV ...
             Vertex   -00136.000000,-00064.000000,+00008.000000
             ...
          End Polygon
       End PolyList
    End Brush
     PrePivot=...
End Actor
...
End Map
```

Facts that matter for edits:

- **Only non-default properties are written.** A property line missing means "class default".
  Swapping an actor's class therefore leaves behind values that were non-default for the old
  class; `remap` drops all but generic ones (Location, Rotation, Tag, Event, …) and reports
  what it dropped.
- **Tag defaults to the class name** (`Tag="Mover"`). A Tag equal to the class name is not a
  deliberate link.
- **Zero vector components are omitted**: `Location=(Y=16.000000)` means X=0, Z=0.
- **Brush order is CSG order.** Never reorder `Class=Brush` actors. Brush vertices are local to
  the brush (relative to Location/PrePivot, before rotation and scale).
- Cross-references look like `NavigationPointList=InventorySpot'DM-Deck16][.InventorySpot206'`.
  Path data (NavigationPointList, Paths(), upstreamPaths(), MyMarker) is rebuilt by Build Paths.

## What a full T3D rebuild loses

Importing a whole T3D into a new map recreates geometry and actors but **not**: textures,
sounds, music or script classes embedded in the map (`MyLevel`), the Screenshot texture if
embedded, the LevelSummary, and the built BSP/lighting (must Build All). `deps` lists embedded
assets — if any exist, edit the map in UnrealEd (paste actors) instead of a full re-import.

## Pasting generated actors

UnrealEd's clipboard uses the same format. `ut99map gen` writes a `Begin Map ... End Map`
fragment; the user copies its whole text and uses Edit > Paste in UnrealEd. Actor names that
clash are renamed by UnrealEd. Whether 469's paste keeps exact coordinates is to be confirmed on
the first use (record the result in `MEMORY.md`).
