# Learning and assessment

Use `AssessmentService` for questions, attempts and grades, `AnalyticsService` for learning events and sessions, `ProgressService` for tracking progress and `StudyToolsService` for study activities. The inputs and returned records come from the core models.

`AssessmentService.submit_answer` and `submit_assessment` return `None` when an
attempt is missing, already submitted or past its minute limit. A timed
attempt expires when the elapsed time reaches the limit. Starting a new
attempt still requires an available allowance. Call `grade_submission` after
`submit_assessment`. Grading returns `None` while the attempt is open. Missing
and non-string coding answers receive zero points.

`ProgressService.track_content_progress` records UTC timestamps as ISO 8601
strings. Each update for the same learner and content keeps `first_accessed`,
refreshes `last_updated` and increments `attempts`. The most recent report
supplies `time_spent` in seconds.

[Source package](https://github.com/docxology/course/tree/main/src/curriculum/learning)
