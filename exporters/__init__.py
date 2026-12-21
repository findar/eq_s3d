"""
exporters
---------
A scene written as files, for one game or engine each. An exporter is a package here with::

    export(scene, spec, out) -> files

``scene`` is the build's ``scene.Scene`` (``BuildResult.scene``, or one loaded back), read and
never changed. ``spec`` is the ZoneSpec it was built from, for what a scene doesn't hold (a server's
rows need its Gates). ``out`` is the output folder as a ``core.paths.OutputRoot``: every write goes
through its ``write_bytes`` or ``write_text``, which refuse a path outside it. ``files`` lists the
paths written, the main one first, each named by ``scene.name``. An option of an exporter's own is
a keyword with a default.
"""
