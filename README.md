# Cardiometry

Cardiometry offers an open framework for calculating quantitative cardiac MRI parameters for research purposes from DICOM images and corresponding segmentations. For more information, read the [publication](https://doi.org/10.1007/s44449-026-00015-0) in European Radiology Cardiovascular and Thoracic.  

*Research use only, not a medical device.*  

## Installation

Install the latest Python version or use an existing environment with version 3.10 or higher. Clone the repository and install with pip.

```bash
git clone https://github.com/ammannc/cardiometry
cd cardiometry
pip install -e .
```

For the Qt-based GUI install the respective dependencies and configure matplotlib to use the QT backend.
```bash
pip install -e ".[gui]"
```
```python
%matplotlib qt   # before any import
```

## Configuration

Check and adjust the configuration file

```
src/cardiometry/config.ini
```

## Quick Start

### Annotation Class

Contours are held in the ImageAnnotation class, which adds plotting functionality.
The ImageAnnotation class enforces type validity during runtime

```python
from cardiometry.annotation import ImageAnnotation, Annotation, LAXAnnotation
from shapely import Point, Polygon, MultiPolygon, LineString

anno = ImageAnnotation(
    lv_endo=Annotation(Polygon()),
    lv_pamu=Annotation(MultiPolygon()),
    lv_lax_endo=LAXAnnotation(LineString(), Point()), # optional Point() for the valve tip
    lv_lax_epi=LAXAnnotation(LineString())
)
```

Export Annotations to the following structure

```
annos
|-- StudyInstanceUID
|-- |-- SOPInstanceUID.json
```

```python
anno.to_json(f'annos/{StudyInstanceUID}/{SOPInstanceUID}.json')
```

To support type hints cast the ImageAnnotation instance to Annotations

```python
from cardiometry.annotation import Annotations
from typing import cast

anno = cast(Annotations, anno)

if 'lv_endo' in anno:
    anno['lv_endo'].geom.exterior
```

### Single Image Classes

The **Image**, **Mapping** and **LGE** classes hold a DICOM image and corresponding annotation.
The easiest way to initialize a single image class from files is using the **from_path** classmethod.
Annotations can be loaded from a directory or passed as an ImageAnnotation instance or dict[SOP, ImageAnnotation]

```python
from cardiometry.image import Image, Mapping
from cardiometry.annotation import ImageAnnotation

image = Image.from_path('path/to/dicom.dcm', 'path/to/annos')

anno = ImageAnnotation.from_json('path/to/image_anno.json')
image = Mapping.from_path('path/to/dicom.dcm', anno)
```

### Stack Classes

The **SAX**, **LAXMonoplane**, **MappingStack** and **LGEStack** classes hold multiple Image Instances.

```python
from cardiometry.image import SAX, LAXMonoplane, MappingStack, LGEStack
sax = SAX.from_paths(['path/to/dicom.dcm', ...], 'path/to/annos')
lax = LAXMonoplane.from_paths(['path/to/dicom.dcm', ...], 'path/to/annos')
maps = MappingStack.from_paths(...)
lges = LGEStack.from_paths(...)
```

The SAX class has LV and RV; the LAXMonoplane LV, RV, LA and RA evaluations as properties. Clinical results may be indexed by either body surface area or height with a **_BSA** or **_H** suffix.

```python
sax.LV.EDV      # LV End-diastolic volume
sax.RV.SV       # RV stroke volume
lax.LA.MAX_BSA  # LA max volume indexed by BSA
lax.RA.EF_H     # RA ejection fraction indexed by height
```

MappingStack and LGEStack classes provide evaluations in their evaluation property.

```python
maps.evaluation.AHA()                        # default safety rim
maps.evaluation.Global(offset=(0.05, 0.20))  # 5% offset from endocardial and 20% from epicardial
lges.evaluation.enhancement('6SD')           # Scar percentage and volume by 6SD method
```

Using the plot() method will visualize most classes in a meaningful way:

```python
image.plot()            # single image plot on current axis
sax.plot()              # interactive short axis stack plot
maps.evaluation.plot()  # AHA model plot
lges.evaluation.plot()  # Interactive Gadolinium Enhancement plot
```

### Biplane LAX Class

The LAXBiplane class calculates biplane LV and LA function provided two LAXMonoplane instances.

```python
from cardiometry.image import LAXMonoplane, LAXBiplane
lax4cv = LAXMonoplane.from_paths(['path/to/dicom.dcm', ...], 'path/to/annos')
lax2cv = LAXMonoplane.from_paths(['path/to/dicom.dcm', ...], 'path/to/annos')
lax = LAXBiplane(lax4cv, lax2cv)
lax.LV.EF  # biplane LV ejection fraction
```

### Result Class

The Result class is a helper to calculate and format the default clinical results for an evaluation.

```python
from cardiometry.result import Result
Result(sax.LV).formatted      # nicely formatted dict
Result(maps.evaluation).json  # JSON serialization
```

## Citation

If you use Cardiometry in your research, please cite:

> Ammann, C., Hadler, T., Reisdorf, P., Hickstein, R., Noyan, H., & Schulz-Menger, J. (2026).
> Cardiometry: open-source research software for computing quantitative parameters in cardiac MRI.
> *European Radiology Cardiovascular and Thoracic*, 1(1), 21.
> https://doi.org/10.1007/s44449-026-00015-0

```bibtex
@article{Ammann2026Cardiometry,
    author  = {Ammann, Clemens and Hadler, Thomas and Reisdorf, Philine and Hickstein, Richard and Noyan, Halil and Schulz-Menger, Jeanette},
    title   = {{Cardiometry}: open-source research software for computing quantitative parameters in cardiac {MRI}},
    journal = {European Radiology Cardiovascular and Thoracic},
    year    = {2026},
    volume  = {1},
    number  = {1},
    pages   = {21},
    doi     = {10.1007/s44449-026-00015-0},
    url     = {https://doi.org/10.1007/s44449-026-00015-0}
}
```
