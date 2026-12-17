# Course API index

The Python distribution is `curriculum-repository`. The import is `curriculum`
and the installed command is `curriculum-server`. Start with the [quickstart](../quickstart.md)
or the [library walkthrough](../library.md).

## Python compatibility exports

The [package initializer](https://github.com/docxology/course/blob/main/src/curriculum/__init__.py)
declares the root exports below. Use the linked module guides for behavior
and package-level imports. The service objects and data models can be used
without starting the HTTP application.

| Area | Root exports |
| --- | --- |
| [Configuration and utilities](../reference/modules/tools.md) | `__version__`, `__author__`, `settings`, `tools` |
| [Core records](../reference/modules/core.md) | `BaseEntity`, `PagedResponse`, `Content`, `ContentVersion`, `ContentStatus`, `ContentFormat`, `ContentType`, `Metadata`, `DublinCore`, `LRMIMetadata`, `ResourceType`, `User`, `UserRole`, `UserPermission`, `ContentAnalytics`, `UserAnalytics`, `SessionAnalytics`, `TimestampMixin`, `UUIDMixin`, `SoftDeleteMixin` |
| [Learning and assessment](../reference/modules/learning.md) | `LearningEvent`, `AnalyticsReport`, `ActivityVerb`, `EventType`, `DeviceType`, `Assessment`, `Question`, `Submission`, `SubmissionResult`, `QuestionType`, `DifficultyLevel`, `GradingStatus`, `AssessmentService`, `AnalyticsService`, `StudyToolsService`, `ProgressService` |
| [Content](../reference/modules/content.md) and [generation](../reference/modules/content_generation.md) | `ContentService`, `MetadataService`, `RenderingService`, `VersionControlService`, `ContentGeneratorService`, `ContentWorkflowService`, `ContentQualityService` |
| [Users](../reference/modules/users.md) and [teachers](../reference/modules/teachers.md) | `UserService`, `AuthenticationService`, `TeacherService`, `CourseManagementService`, `StudentManagementService` |
| [Search and course sites](../reference/modules/search.md) | `SearchService`, `WebsiteService`, `VisualizationService` |
| [AI-assisted learning](../reference/modules/ai.md) | `ResearchToolsService`, `AIFeaturesService`, `ContentCreationService` |
| [Communication](../reference/modules/communication.md), [accessibility](../reference/modules/accessibility.md), and [mobile](../reference/modules/mobile.md) | `CommunicationService`, `CollaborationService`, `AccessibilityService`, `MobileService`, `OfflineService` |
| [Integration and export](../reference/modules/integration.md) | `ExportService`, `GamificationService`, `DistributionService`, `IntegrationService` |
| [Documentation generator](../reference/modules/documentation.md) | `DocumentationGeneratorService` |

## HTTP and command interfaces

Use `curriculum-server serve` to start the development app.
The [HTTP reference](../reference/api.md) shows the generated OpenAPI entry
points and route groups. The [architecture guide](../architecture.md) maps
the routers to services and explains local state. See the
[development guide](../development/testing.md) for the site and test commands.
