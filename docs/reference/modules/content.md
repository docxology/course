# Content

Use `ContentService` for creating, listing and updating content. `VersionControlService` manages explicit revisions, `MetadataService` manages metadata, and `RenderingService` handles format conversion. Start with the [local library example](../../library.md).

`list_content` accepts optional `search` and `visible` keyword arguments.
Search matches a case-insensitive substring of the title, description or
a tag. The visibility predicate receives each candidate `Content` and can
exclude it before totals and pagination. The separate `search_content`
convenience method still returns at most 20 items by default.

[Source package](https://github.com/docxology/course/tree/main/src/curriculum/content)
