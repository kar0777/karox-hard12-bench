You are solving a software engineering issue in the supplied repository. Inspect the repository, implement the requested production-code change, and run appropriate tests. Do not stop at analysis when a code change is required. Do not search online, inspect repository remotes for the ready-made solution, or access issue/PR pages. Do not modify benchmark tests unless the task explicitly requires test changes. Do not commit, push, reset, or rewrite repository history. Leave the working tree containing your final solution.

Issue:

Sub-chunk slicing of uncompressed arrays should allow the first axis with chunk length > 1, not only axis 0

`ManifestArray.__getitem__` can slice inside a single chunk of an uncompressed array by rewriting the chunk reference's byte offset and length. But it only allows this along axis 0 (or `order[0]` with a `TransposeCodec`), via `_uncompressed_sub_chunk_axis`. When the leading axes have chunk length 1, as with one time step per chunk, axis 0 can't be sliced further, and the next axis is already the largest-stride axis in the bytes. VirtualiZarr raises `SubChunkIndexingError` even though the requested slice is a contiguous byte range.

## Real-world case

NOAA's public ROMS output in `s3://noaa-nos-eccofs-pds` is NetCDF-3 64-bit offset, uncompressed, with one time step per file. For example, `his/eccofs_his_20260608_0001.nc`, variable `temp`:

- shape `(1, 50, 1443, 1667)`, a single chunk of the same shape, codecs `[BytesCodec]`
- one manifest entry: offset 1644673432, length 481096200 (= 50 × 1443 × 1667 × 4)

Each vertical level is a contiguous run of 9,621,924 bytes, so selecting level `k` is the byte range `offset + k * 9621924` of length 9621924. Splitting these records per level would turn one ~480 MB chunk into 50 chunks of ~9.6 MB, which makes reading one level or one point much cheaper.

## Reproduction (VirtualiZarr 2.8.0, Python 3.13)

```python
from obstore.store import S3Store
from obspec_utils.registry import ObjectStoreRegistry
from virtualizarr import open_virtual_dataset
from virtualizarr.parsers import NetCDF3Parser

B = "noaa-nos-eccofs-pds"; P = f"s3://{B}/"
reg = ObjectStoreRegistry({P.rstrip("/"): S3Store(B, region="us-east-1", skip_signature=True)})
v = open_virtual_dataset(P + "his/eccofs_his_20260608_0001.nc", registry=reg,
                         parser=NetCDF3Parser(), loadable_variables=["ocean_time"])
m = v["temp"].data
m[:, 0:1, :, :]
```

Actual:

```
SubChunkIndexingError: Cannot index ManifestArray axis of length 50 and chunk length 50 with slice(0, 1, None):
slice would split individual chunks, which a ManifestArray cannot do without loading the underlying data.
```

Expected: a `ManifestArray` of shape `(1, 1, 1443, 1667)` with chunk shape `(1, 1, 1443, 1667)` and a single reference with offset `1644673432` and length `9621924`.

## Test of the proposed change

I monkeypatched `virtualizarr.manifests.indexing._uncompressed_sub_chunk_axis` to return the first axis whose chunk length is greater than 1 instead of 0:

```python
orig = ix._uncompressed_sub_chunk_axis
def patched(metadata):
    ax = orig(metadata)
    if ax is None:
        return None
    for i, n in enumerate(metadata.chunk_grid.chunk_shape):
        if n > 1:
            return i
    return ax
```

With that, `m[:, sl, :, :]` gave the expected shape, chunk shape, offset and length for `0:1`, `2:5` and `49:50`. For example, `2:5` gives shape `(1, 3, 1443, 1667)` with offset `base + 2 * 9621924` and length `3 * 9621924`. I checked only the reference arithmetic. I haven't compared values read from the data against the source.

## Suggested change

Generalize `_uncompressed_sub_chunk_axis` so the eligible axis is the first axis, in storage order, whose chunk length is greater than 1. All earlier axes must have chunk length 1 (so that byte order is unaffected), and the existing `TransposeCodec` handling should still apply. My monkeypatch above is only a sketch and doesn't handle the transpose case.

This is also what the docstring suggests is wanted: "picking a single timestep from a multi-row chunk". It would extend the same behavior to arrays whose time axis has length 1 per chunk.

## Related question

Even with this, a slice only yields a view of one chunk. Is there an intended way to *split* a chunk into several smaller chunks, one reference per level? Splitting would give a manifest with 50 references per record, which readers could fetch separately. If not, would you accept a helper for it, built on the same eligibility rule?

## Versions

virtualizarr 2.8.0, zarr 3.4.2, icechunk 2.3.1, xarray 2026.9.0, Python 3.13.

