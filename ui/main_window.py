#!/usr/bin/env python3
"""Main window for Roohu AI v2.0"""

from datetime import datetime
from typing import Any

from PySide6.QtCore import Qt, QTimer, Slot
from PySide6.QtGui import QColor, QFont, QTextCursor, QTextFormat
from PySide6.QtWidgets import (
    QApplication,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from brain.task_engine import task_engine


class LiveExecutionLogPanel(QWidget):
    """Live execution log panel with color-coded status."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.layout = QVBoxLayout(self)
        self.layout.setContentsMargins(0, 0, 0, 0)

        log_header = QLabel("Execution Log")
        log_header.setStyleSheet("""
            QLabel {
                font-weight: bold;
                color: #3498db;
                padding: 8px;
                background-color: #ecf0f1;
            }
        """)
        log_header.setAlignment(Qt.AlignCenter)
        self.layout.addWidget(log_header)

        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setFont(QFont("Monospace", 9))
        self.log_text.setStyleSheet("""
            QTextEdit {
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                padding: 8px;
            }
        """)
        self.layout.addWidget(self.log_text)

        self._auto_scroll_timer = QTimer(self)
        self._auto_scroll_timer.timeout.connect(self._auto_scroll)
        self._auto_scroll_timer.start(100)

    def add_log(self, message: str, status_type: str = "working"):
        """Add a log entry with color-coded status."""
        timestamp = datetime.now().strftime("%H:%M:%S")

        color_map = {
            "planning": QColor(52, 152, 219),
            "working": QColor(241, 196, 15),
            "success": QColor(46, 204, 113),
            "error": QColor(231, 76, 60),
            "default": QColor(52, 73, 94)
        }

        color = color_map.get(status_type, color_map["default"])
        formatted_msg = f"[{timestamp}] {message}"

        cursor = self.log_text.textCursor()
        cursor.movePosition(QTextCursor.End)

        text_char_format = QTextFormat()
        text_char_format.setForeground(color)

        self.log_text.setTextCursor(cursor)
        self.log_text.textCursor().insertText(formatted_msg + "\n")

    def _auto_scroll(self):
        """Auto-scroll to the bottom."""
        scrollbar = self.log_text.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())


class TaskProgressPanel(QWidget):
    """Task progress panel with detailed execution information."""

    def __init__(self, parent=None):
        super().__init__(parent)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        header = QLabel("Current Task")
        header.setStyleSheet("""
            QLabel {
                font-weight: bold;
                font-size: 14px;
                color: #2c3e50;
                padding: 10px;
                background-color: #ecf0f1;
                border-radius: 5px;
            }
        """)
        header.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(header)

        self.goal_label = QLabel("No active task")
        self.goal_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                color: #34495e;
                padding: 8px;
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 4px;
            }
        """)
        self.goal_label.setWordWrap(True)
        main_layout.addWidget(self.goal_label)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                height: 20px;
                border: 1px solid #bdc3c7;
                border-radius: 5px;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #3498db;
                border-radius: 4px;
            }
        """)
        main_layout.addWidget(self.progress_bar)

        info_grid = QGridLayout()
        info_grid.setSpacing(10)
        info_grid.setContentsMargins(0, 0, 0, 0)

        self.current_agent_label = QLabel("Agent: N/A")
        self._setup_info_label(self.current_agent_label)
        info_grid.addWidget(QLabel("Current Agent:"), 0, 0)
        info_grid.addWidget(self.current_agent_label, 0, 1)

        self.current_tool_label = QLabel("Tool: N/A")
        self._setup_info_label(self.current_tool_label)
        info_grid.addWidget(QLabel("Current Tool:"), 0, 2)
        info_grid.addWidget(self.current_tool_label, 0, 3)

        self.time_label = QLabel("Time: 00:00")
        self._setup_info_label(self.time_label)
        info_grid.addWidget(QLabel("Elapsed:"), 1, 0)
        info_grid.addWidget(self.time_label, 1, 1)

        main_layout.addLayout(info_grid)

        self.log_label = QLabel("Execution Log")
        self._setup_info_label(self.log_label)
        main_layout.addWidget(self.log_label)

        self.tools_label = QLabel("Tools Used: ")
        self._setup_info_label(self.tools_label)
        main_layout.addWidget(self.tools_label)

        main_layout.addStretch()

        self._start_time = None
        self._elapsed_timer = QTimer(self)
        self._elapsed_timer.timeout.connect(self._update_elapsed_time)

    def _setup_info_label(self, label: QLabel):
        """Setup common label styling."""
        label.setStyleSheet("""
            QLabel {
                padding: 5px;
                background-color: #f8f9fa;
                border: 1px solid #dee2e6;
                border-radius: 3px;
                min-height: 20px;
            }
        """)

    def update_task(self, task_info: dict[str, Any]):
        """Update the task progress panel."""
        self.goal_label.setText(task_info.get("goal", "No goal"))

        steps_completed = 0
        total_steps = 0
        status_text = task_info.get("status", "unknown")

        if status_text == "running" and "steps" in task_info:
            for step in task_info["steps"]:
                total_steps += 1
                if step.get("status") == "completed" or step.get("status") == "skipped":
                    steps_completed += 1

        if total_steps > 0:
            self.progress_bar.setValue(int((steps_completed / total_steps) * 100))
            self.progress_bar.setFormat(f"{steps_completed}/{total_steps}")
        else:
            self.progress_bar.setValue(0)
            self.progress_bar.setFormat("0/0")

        self.current_agent_label.setText(f"Agent: {task_info.get('agent', 'N/A')}")
        self.current_tool_label.setText(f"Tool: {task_info.get('tool', 'N/A')}")

        if status_text == "running":
            if not self._start_time:
                self._start_time = datetime.now()
                self._elapsed_timer.start(1000)

            elapsed = datetime.now() - self._start_time
            minutes = int(elapsed.total_seconds() // 60)
            seconds = int(elapsed.total_seconds() % 60)
            self.time_label.setText(f"Time: {minutes:02d}:{seconds:02d}")
        else:
            if self._start_time:
                self._elapsed_timer.stop()
                self._start_time = None
            self.time_label.setText(f"Time: {task_info.get('time', '00:00')}")

        self.log_label.setText(f"Execution Log: {task_info.get('log_count', 0)} entries")
        tools_text = "Tools Used: "
        if task_info.get("tools_used"):
            tools_text += ", ".join(task_info["tools_used"])
        else:
            tools_text += "None"
        self.tools_label.setText(tools_text)

    def _update_elapsed_time(self):
        """Update elapsed time display."""
        if self._start_time:
            elapsed = datetime.now() - self._start_time
            minutes = int(elapsed.total_seconds() // 60)
            seconds = int(elapsed.total_seconds() % 60)
            self.time_label.setText(f"Time: {minutes:02d}:{seconds:02d}")


class AgentStatusPanel(QWidget):
    """Agent status panel with live agent status cards."""

    def __init__(self, parent=None):
        super().__init__(parent)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        header = QLabel("Agent Status")
        header.setStyleSheet("""
            QLabel {
                font-weight: bold;
                color: #3498db;
                padding: 8px;
                background-color: #ecf0f1;
                text-align: center;
            }
        """)
        header.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(header)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                border: 1px solid #dee2e6;
                background-color: white;
            }
        """)

        self.agent_widget = QWidget()
        self.agent_layout = QGridLayout(self.agent_widget)
        self.agent_layout.setSpacing(8)
        self.agent_layout.setContentsMargins(8, 8, 8, 8)

        self.scroll_area.setWidget(self.agent_widget)
        main_layout.addWidget(self.scroll_area)

        self._agent_statuses = {}

    def update_agent_status(self, agent_id: str, status: str, message: str = ""):
        """Update the status of an agent."""
        self._agent_statuses[agent_id] = status

        for i in range(self.agent_layout.count()):
            widget = self.agent_layout.itemAt(i).widget()
            if widget and hasattr(widget, "agent_id") and widget.agent_id == agent_id:
                self._update_agent_card(widget, status, message)
                break
        else:
            self._add_agent_card(agent_id, status, message)

    def _update_agent_card(self, card: QWidget, status: str, message: str):
        """Update an existing agent card."""
        status_map = {
            "idle": ("🟢 Idle", QColor(46, 204, 113)),
            "working": ("🟡 Working", QColor(241, 196, 15)),
            "waiting": ("🔵 Waiting", QColor(52, 152, 219)),
            "error": ("🔴 Error", QColor(231, 76, 60)),
            "default": ("⚪ Unknown", QColor(149, 165, 166))
        }

        status_text, color = status_map.get(status, status_map["default"])

        if card and hasattr(card, "status_label"):
            card.status_label.setText(status_text)
            card.status_label.setStyleSheet(f"""
                QLabel {{
                    color: {color.name()};
                    font-weight: bold;
                }}
            """)

        if message and hasattr(card, "message_label"):
            card.message_label.setText(message)

    def _add_agent_card(self, agent_id: str, status: str, message: str):
        """Add a new agent card."""
        card = QWidget()
        card.setObjectName(f"agent_{agent_id}")
        card.agent_id = agent_id

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(8, 8, 8, 8)
        card_layout.setSpacing(5)

        status_map = {
            "idle": ("🟢 Idle", QColor(46, 204, 113)),
            "working": ("🟡 Working", QColor(241, 196, 15)),
            "waiting": ("🔵 Waiting", QColor(52, 152, 219)),
            "error": ("🔴 Error", QColor(231, 76, 60)),
            "default": ("⚪ Unknown", QColor(149, 165, 166))
        }

        status_text, color = status_map.get(status, status_map["default"])

        agent_label = QLabel(agent_id.capitalize())
        agent_label.setStyleSheet("""
            QLabel {
                font-weight: bold;
                font-size: 14px;
                color: #2c3e50;
            }
        """)

        card_layout.addWidget(agent_label)

        self.status_label = QLabel(status_text)
        self.status_label.setStyleSheet(f"""
            QLabel {{
                color: {color.name()};
                font-weight: bold;
            }}
        """)
        card.status_label = self.status_label
        card_layout.addWidget(self.status_label)

        self.message_label = QLabel(message)
        self.message_label.setStyleSheet("""
            QLabel {
                font-size: 11px;
                color: #7f8c8d;
                font-style: italic;
            }
        """)
        self.message_label.setWordWrap(True)
        card.message_label = self.message_label
        card_layout.addWidget(self.message_label)

        row = len(self._agent_statuses) // 3
        col = len(self._agent_statuses) % 3
        self.agent_layout.addWidget(card, row, col)

    def update_all_agents(self, agent_list: list[str]):
        """Ensure all agents in the list have cards."""
        for agent_id in agent_list:
            if agent_id not in self._agent_statuses:
                self.update_agent_status(agent_id, "idle")


class ExecutionTimelinePanel(QWidget):
    """Execution timeline panel showing task progress."""

    def __init__(self, parent=None):
        super().__init__(parent)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)

        header = QLabel("Execution Timeline")
        header.setStyleSheet("""
            QLabel {
                font-weight: bold;
                color: #3498db;
                padding: 8px;
                background-color: #ecf0f1;
                text-align: center;
            }
        """)
        header.setAlignment(Qt.AlignCenter)
        main_layout.addWidget(header)

        self.timeline_container = QWidget()
        self.timeline_layout = QVBoxLayout(self.timeline_container)
        self.timeline_layout.setSpacing(5)
        self.timeline_layout.setContentsMargins(10, 10, 10, 8)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setWidget(self.timeline_container)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                border: 1px solid #dee2e6;
                background-color: white;
            }
        """)

        main_layout.addWidget(self.scroll_area)

        self._timeline_items = []

    def add_timeline_item(self, message: str, status: str = "pending"):
        """Add an item to the timeline."""
        status_map = {
            "completed": ("✓", QColor(46, 204, 113)),
            "failed": ("✗", QColor(231, 76, 60)),
            "skipped": ("⊘", QColor(149, 165, 166)),
            "running": ("⟳", QColor(52, 152, 219)),
            "pending": ("○", QColor(149, 165, 166))
        }

        status_symbol, color = status_map.get(status, status_map["pending"])

        item_widget = QWidget()
        item_layout = QHBoxLayout(item_widget)
        item_layout.setContentsMargins(0, 0, 0, 0)
        item_layout.setSpacing(8)

        status_label = QLabel(status_symbol)
        status_label.setStyleSheet(f"""
            QLabel {{
                color: {color.name()};
                font-weight: bold;
                font-size: 12px;
            }}
        """)

        message_label = QLabel(message)
        message_label.setStyleSheet("""
            QLabel {
                font-size: 12px;
                color: #2c3e50;
            }
        """)

        item_layout.addWidget(status_label)
        item_layout.addWidget(message_label)
        item_layout.addStretch()

        self.timeline_layout.addWidget(item_widget)
        self.timeline_items.append(item_widget)

        scrollbar = self.scroll_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def clear_timeline(self):
        """Clear all timeline items."""
        for item in self.timeline_items:
            item.deleteLater()
        self.timeline_items.clear()


class NotificationsPanel(QWidget):
    """Desktop notifications panel."""

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(5)

        header = QLabel("Notifications")
        header.setStyleSheet("""
            QLabel {
                font-weight: bold;
                color: #3498db;
                padding: 4px;
            }
        """)
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setFixedHeight(150)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                border: 1px solid #dee2e6;
                background-color: #f8f9fa;
            }
        """)

        self.notification_widget = QWidget()
        self.notification_layout = QVBoxLayout(self.notification_widget)
        self.notification_layout.setContentsMargins(5, 5, 5, 5)
        self.notification_layout.setSpacing(5)

        self.scroll_area.setWidget(self.notification_widget)
        layout.addWidget(self.scroll_area)

        self._notification_timers = []

    def add_notification(self, title: str, message: str, type: str = "info"):
        """Add a notification."""
        type_map = {
            "success": QColor(46, 204, 113),
            "error": QColor(231, 76, 60),
            "warning": QColor(241, 196, 15),
            "info": QColor(52, 152, 219)
        }
        color = type_map.get(type, type_map["info"])

        notification_widget = QWidget()
        layout = QVBoxLayout(notification_widget)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(2)

        title_label = QLabel(title)
        title_label.setStyleSheet(f"""
            QLabel {{
                font-weight: bold;
                color: {color.name()};
            }}
        """)

        message_label = QLabel(message)
        message_label.setStyleSheet("""
            QLabel {
                font-size: 11px;
                color: #2c3e50;
            }
        """)
        message_label.setWordWrap(True)

        layout.addWidget(title_label)
        layout.addWidget(message_label)

        self.notification_layout.addWidget(notification_widget)

        scrollbar = self.scroll_area.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

        auto_remove_timer = QTimer(self)
        auto_remove_timer.setSingleShot(True)
        auto_remove_timer.timeout.connect(lambda: self._remove_notification(notification_widget))
        auto_remove_timer.start(5000)
        self._notification_timers.append(auto_remove_timer)

    def _remove_notification(self, notification_widget):
        """Remove a notification widget."""
        if notification_widget in self.notification_layout:
            self.notification_layout.removeWidget(notification_widget)
            notification_widget.deleteLater()


class ChatWidget(QWidget):
    """Enhanced chat widget with streaming support."""

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setFont(QFont("Sans", 10))
        self.chat_display.setStyleSheet("""
            QTextEdit {
                background-color: #ffffff;
                border: 1px solid #dee2e6;
                padding: 10px;
            }
        """)

        layout.addWidget(self.chat_display)

        controls_layout = QHBoxLayout()
        controls_layout.setContentsMargins(8, 8, 8, 8)
        controls_layout.setSpacing(8)

        self.stop_button = QPushButton("⏸ Stop Generation")
        self.stop_button.setEnabled(False)
        self.stop_button.clicked.connect(self._on_stop_clicked)
        controls_layout.addWidget(self.stop_button)

        self.retry_button = QPushButton("🔄 Retry")
        self.retry_button.setEnabled(False)
        self.retry_button.clicked.connect(self._on_retry_clicked)
        controls_layout.addWidget(self.retry_button)

        self.copy_button = QPushButton("📋 Copy")
        self.copy_button.clicked.connect(self._on_copy_clicked)
        controls_layout.addWidget(self.copy_button)

        self.regenerate_button = QPushButton("🔄 Regenerate")
        self.regenerate_button.clicked.connect(self._on_regenerate_clicked)
        controls_layout.addWidget(self.regenerate_button)

        controls_layout.addStretch()

        self.typing_indicator = QLabel("Agent is thinking...")
        self.typing_indicator.setStyleSheet("""
            QLabel {
                color: #7f8c8d;
                font-style: italic;
                padding: 5px;
                font-size: 12px;
            }
        """)
        self.typing_indicator.hide()
        controls_layout.addWidget(self.typing_indicator)

        layout.addLayout(controls_layout)

    def add_message(self, role: str, content: str, timestamp: bool = True):
        """Add a message to the chat."""
        timestamp_str = f"[{datetime.now().strftime('%H:%M:%S')}] " if timestamp else ""

        if role == "user":
            self.chat_display.append(f"{timestamp_str}You: {content}\n")
        elif role == "assistant":
            self.chat_display.append(f"{timestamp_str}Roohu: {content}\n")
        elif role == "system":
            self.chat_display.append(f"{timestamp_str}[System] {content}\n")

        scrollbar = self.chat_display.verticalScrollBar()
        scrollbar.setValue(scrollbar.maximum())

    def set_typing(self, typing: bool):
        """Set typing indicator visibility."""
        self.typing_indicator.setVisible(typing)
        self.stop_button.setEnabled(typing)

    def clear_chat(self):
        """Clear the chat display."""
        self.chat_display.clear()

    def _on_stop_clicked(self):
        """Handle stop generation button click."""
        pass

    def _on_retry_clicked(self):
        """Handle retry button click."""
        pass

    def _on_copy_clicked(self):
        """Handle copy button click."""
        QApplication.clipboard().setText(self.chat_display.toPlainText())

    def _on_regenerate_clicked(self):
        """Handle regenerate button click."""
        pass


class MainWindow(QMainWindow):
    """Main application window."""

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Roohu AI v2.0 - Autonomous AI")
        self.setMinimumSize(1200, 800)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.left_panel = self._create_left_panel()
        main_layout.addWidget(self.left_panel, 1)

        self.right_panel = self._create_right_panel()
        main_layout.addWidget(self.right_panel, 1)

        self._setup_task_engine()
        self._setup_timers()

    def _create_left_panel(self) -> QWidget:
        """Create the left panel with task progress and log panels."""
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(8, 8, 8, 8)
        left_layout.setSpacing(10)

        progress_group = QGroupBox("Task Progress")
        progress_group_layout = QVBoxLayout(progress_group)
        progress_group_layout.setContentsMargins(0, 0, 0, 0)
        progress_group_layout.setSpacing(8)

        self.task_progress_panel = TaskProgressPanel()
        progress_group_layout.addWidget(self.task_progress_panel)
        left_layout.addWidget(progress_group)

        log_group = QGroupBox("Live Execution Log")
        log_group_layout = QVBoxLayout(log_group)
        log_group_layout.setContentsMargins(0, 0, 0, 0)
        log_group_layout.setSpacing(8)

        self.log_panel = LiveExecutionLogPanel()
        log_group_layout.addWidget(self.log_panel)
        left_layout.addWidget(log_group)

        timeline_group = QGroupBox("Execution Timeline")
        timeline_group_layout = QVBoxLayout(timeline_group)
        timeline_group_layout.setContentsMargins(0, 0, 0, 0)
        timeline_group_layout.setSpacing(8)

        self.timeline_panel = ExecutionTimelinePanel()
        timeline_group_layout.addWidget(self.timeline_panel)
        left_layout.addWidget(timeline_group)

        return left_widget

    def _create_right_panel(self) -> QWidget:
        """Create the right panel with agent status and chat."""
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(8, 8, 8, 8)
        right_layout.setSpacing(10)

        chat_group = QGroupBox("Chat")
        chat_group_layout = QVBoxLayout(chat_group)
        chat_group_layout.setContentsMargins(0, 0, 0, 0)
        chat_group_layout.setSpacing(8)

        self.chat_widget = ChatWidget()
        chat_group_layout.addWidget(self.chat_widget)
        right_layout.addWidget(chat_group)

        agent_group = QGroupBox("Agent Status")
        agent_group_layout = QVBoxLayout(agent_group)
        agent_group_layout.setContentsMargins(0, 0, 0, 0)
        agent_group_layout.setSpacing(8)

        self.agent_status_panel = AgentStatusPanel()
        agent_group_layout.addWidget(self.agent_status_panel)
        right_layout.addWidget(agent_group)

        notifications_group = QGroupBox("Notifications")
        notifications_group_layout = QVBoxLayout(notifications_group)
        notifications_group_layout.setContentsMargins(0, 0, 0, 0)
        notifications_group_layout.setSpacing(8)

        self.notifications_panel = NotificationsPanel()
        notifications_group_layout.addWidget(self.notifications_panel)
        right_layout.addWidget(notifications_group)

        return right_widget

    def _setup_task_engine(self):
        """Setup the task engine with callbacks."""
        self.task_engine = task_engine

        self.task_engine.set_step_callback(self._on_step_update)
        self.task_engine.set_stream_callback(self._on_stream_update)

    def _setup_timers(self):
        """Setup timers for periodic updates."""
        self._status_update_timer = QTimer(self)
        self._status_update_timer.timeout.connect(self._update_agent_status)
        self._status_update_timer.start(2000)

    def _on_step_update(self, step_data):
        """Handle step update from task engine."""
        from brain.task_engine import StepStatus

        self.log_panel.add_log(f"Step {step_data.step_id}: {step_data.description} - {step_data.status.value}",
                               step_data.status.value)
        self.timeline_panel.add_timeline_item(
            f"Step {step_data.step_id}: {step_data.description}",
            step_data.status.value
        )

        if step_data.status == StepStatus.RUNNING:
            self.task_progress_panel.update_task({
                "status": "running",
                "agent": step_data.agent,
                "tool": step_data.tool,
                "steps": [step_data],
                "log_count": self.log_panel.log_text.toPlainText().count("\n")
            })

    def _on_stream_update(self, stream_data):
        """Handle stream update from task engine."""
        stream_type = stream_data.get("type")

        if stream_type == "task_started":
            self.task_progress_panel.update_task({
                "goal": stream_data.get("goal"),
                "status": "running",
                "steps": []
            })
            self.agent_status_panel.update_all_agents(["manager", "research", "browser", "coding", "file_manager"])
            self.notifications_panel.add_notification(
                "Task Started",
                f"Starting task: {stream_data.get('goal')}",
                "info"
            )

        elif stream_type == "step_update":
            self.task_progress_panel.update_task({
                "agent": stream_data.get("agent"),
                "tool": stream_data.get("tool"),
                "status": "running"
            })

        self.chat_widget.add_message(
            "assistant",
            stream_data.get("description", ""),
            timestamp=False
        )

    @Slot()
    def _update_agent_status(self):
        """Periodically update agent statuses."""
        agent_list = ["manager", "research", "browser", "coding", "file_manager", "voice", "vision"]

        for agent in agent_list:
            if self.task_engine.current_task:
                for step in self.task_engine.current_task.steps:
                    if step.agent == agent:
                        status = "working" if step.status.value == "running" else "idle"
                        message = step.description if step.status.value == "running" else ""
                        self.agent_status_panel.update_agent_status(agent, status, message)
                    else:
                        self.agent_status_panel.update_agent_status(agent, "idle", "")

    def show_event(self):
        """Show event handler."""
        self.chat_widget.add_message(
            "system",
            "Welcome to Roohu AI v2.0!",
            timestamp=True
        )


def run_gui():
    """Run the GUI application."""
    app = QApplication([])

    window = MainWindow()
    window.show()

    app.exec()


if __name__ == "__main__":
    run_gui()
