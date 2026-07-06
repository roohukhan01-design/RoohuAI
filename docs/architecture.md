# RoohuAI Architecture

```
+------------------------------------------------------------------+
|                         GUI (PySide6)                            |
|  +------------+  +----------+  +-----------+  +---------------+  |
|  | Chat       |  | Task     |  | Live      |  | Agent Status  |  |
|  | Widget     |  | Progress |  | Log       |  | Cards         |  |
|  +------------+  +----------+  +-----------+  +---------------+  |
+------------------------------------------------------------------+
                               |
+-------------------------------v----------------------------------+
|                         Manager Agent                            |
|                   Routes requests to agents                      |
+-------------------------------+----------------------------------+
                                |
                    +-----------v-----------+
                    |      Planner          |
                    |   Generates plan      |
                    |   (goal + steps)      |
                    +-----------+-----------+
                                |
                    +-----------v-----------+
                    |     Task Engine       |
                    |  Executes steps       |
                    |  Parallel support     |
                    |  Approval checks      |
                    |  Live streaming       |
                    +-----------+-----------+
                                |
           +--------------------+--------------------+
           |                    |                    |
+----------v--------+ +--------v--------+ +---------v---------+
|   Coding Agent    | |  Browser Agent  | |  Research Agent   |
|   Code generation | | Web automation  | |  Web search       |
+-------------------+ +-----------------+ +-------------------+
+----------v--------+ +--------v--------+ +---------v---------+
|   Voice Agent     | |  Vision Agent   | |  Image Agent      |
|   STT / TTS       | |  OCR / Camera   | |  Image generation |
+-------------------+ +-----------------+ +-------------------+
|   Video Agent     | |  Social Agent   | |  Planner Agent    |
|   YouTube scripts | |  Social media   | |  Task planning    |
+-------------------+ +-----------------+ +-------------------+
                                |
           +--------------------+--------------------+
           |                    |                    |
+----------v--------+ +--------v--------+ +---------v---------+
|  Tool Manager     | |   Memory        | |  Plugin System    |
|  Execute tools    | |   SQLite/JSON   | |  Plugin discovery |
|  Web search       | |   User profile  | |  Manifest loading |
|  File operations  | |   Conversation  | |                   |
|  Browser control  | |   Task history  | |                   |
|  Python execution | |                 | |                   |
+-------------------+ +-----------------+ +-------------------+
           |
+----------v--------+
|   Brain Modules   |
|  LLM interface    |
|  Model Manager    |
|  Approval System  |
|  Agent Comms      |
+-------------------+
```
