from deepdiff import DeepDiff

def compute_diff(old, new):
    return DeepDiff(
        old, new,
        ignore_order=True,
        exclude_paths={"root['timestamp']", "root['schema_version']"},
        verbose_level=2
    )
