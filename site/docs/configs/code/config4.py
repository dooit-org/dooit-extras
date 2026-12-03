from dooit.api import Todo
from dooit.api.theme import DooitThemeBase
from dooit.ui.api import DooitAPI, subscribe
from dooit.ui.api.events import Startup
from dooit.ui.api.widgets import TodoWidget
from rich.style import Style
from rich.text import Text

from dooit_extras.bar_widgets import *
from dooit_extras.formatters import *
from dooit_extras.scripts import *


class TokyoNight(DooitThemeBase):
    _name: str = "dooit-tokyo-night"

    # background colors
    background1: str = "#1a1b26"  # Darkest
    background2: str = "#24283b"  # Lighter
    background3: str = "#414868"  # Lightest

    # foreground colors
    foreground1: str = "#9aa5ce"  # Darkest
    foreground2: str = "#a9b1d6"  # Lighter
    foreground3: str = "#c0caf5"  # Lightest

    # other colors
    red: str = "#f7768e"
    orange: str = "#ff9e64"
    yellow: str = "#e0af68"
    green: str = "#9ece6a"
    blue: str = "#7aa2f7"
    purple: str = "#9d7cd8"
    magenta: str = "#bb9af7"
    cyan: str = "#7dcfff"

    # accent colors
    primary: str = blue
    secondary: str = magenta


@subscribe(Startup)
def setup_colorscheme(api: DooitAPI, _):
    api.css.set_theme(TokyoNight)


@subscribe(Startup)
def setup_formatters(api: DooitAPI, _):
    fmt = api.formatter
    theme = api.vars.theme

    # ------- WORKSPACES -------
    format = Text(" ({}) ", style=theme.secondary).markup
    fmt.workspaces.description.add(description_children_count(format))

    # --------- TODOS ---------
    # status formatter
    fmt.todos.status.add(status_icons(completed="󰄲 ", pending="󰄱 ", overdue="󰡅 "))

    # urgency formatter
    u_icons = {1: "  󰲠", 2: "  󰲢", 3: "  󰲤", 4: "  󰲦"}
    fmt.todos.urgency.add(urgency_icons(icons=u_icons))

    # due formatter
    fmt.todos.due.add(due_casual_format())
    fmt.todos.due.add(due_icon(completed="󰃯 ", pending="󰃰 ", overdue="󰃮 "))

    # effort formatter
    fmt.todos.effort.add(effort_icon(icon="󱎫 "))

    # recurrence formatter
    fmt.todos.recurrence.add(recurrence_icon(icon="󰑖 ", color=theme.cyan))

    # description formatter
    format = Text("  {completed_count}/{total_count}", style=theme.green).markup
    fmt.todos.description.add(todo_description_progress(fmt=format))
    fmt.todos.description.add(description_highlight_tags(fmt="󰓹 {}"))
    fmt.todos.description.add(description_strike_completed())


@subscribe(Startup)
def setup_layout(api: DooitAPI, _):
    api.layouts.todo_layout = [
        TodoWidget.status,
        TodoWidget.description,
        TodoWidget.recurrence,
        TodoWidget.effort,
        TodoWidget.due,
        TodoWidget.urgency,
    ]


@subscribe(Startup)
def setup_bar(api: DooitAPI, _):
    theme = api.vars.theme
    mode_style = Style(color=theme.background1, bgcolor=theme.primary, bold=True)

    widgets = [
        Mode(
            api,
            format_normal=" 󰒲 NORMAL ",
            format_insert=" 󰏫 INSERT ",
            fmt=Text("{}", style=mode_style).markup,
        ),
        Powerline.right_arrow(api, fg=theme.primary, bg=theme.background3),
        CurrentWorkspace(api, fmt=" 󰉋 {} ", fg=theme.foreground3, bg=theme.background3),
        Powerline.right_arrow(api, fg=theme.background3),
        Spacer(api, width=0),
        Powerline.left_arrow(api, fg=theme.secondary),
        WorkspaceProgress(api, fmt=" 󰄬 {}% ", bg=theme.secondary),
        Powerline.left_arrow(api, fg=theme.background3, bg=theme.secondary),
        Date(api, fmt=" 󰃭 {} ", fg=theme.foreground3, bg=theme.background3),
        Powerline.left_arrow(api, fg=theme.primary, bg=theme.background3),
        Clock(api, format="%H:%M", fmt=" 󰥔 {} ", bg=theme.primary),
    ]
    api.bar.set(widgets)


@subscribe(Startup)
def setup_dashboard(api: DooitAPI, _):
    theme = api.vars.theme

    ascii_art = r"""
       *        .            .                 *
   .        _____     _                         .
      *    |_   _|__ | | ___   _  ___      *
             | |/ _ \| |/ / | | |/ _ \
    .        | | (_) |   <| |_| | (_) |   .
             |_|\___/|_|\_\\__, |\___/          *
       *                   |___/  N I G H T
  .          .                         .
    """

    ascii_art = Text(ascii_art, style=theme.primary)
    ascii_art.highlight_words(["N I G H T"], style=theme.secondary)
    ascii_art.highlight_words(["*", "."], style=theme.yellow)

    due_today = sum([1 for i in Todo.all() if i.is_due_today and i.is_pending])
    overdue = sum([1 for i in Todo.all() if i.is_overdue])

    header = Text(
        "The city sleeps, but my todo list never does",
        style=Style(color=theme.secondary, bold=True, italic=True),
    )

    items = [
        header,
        ascii_art,
        "",
        Text(f"󰃰 Tasks due today: {due_today}", style=theme.cyan),
        Text(f"󰃮 Tasks overdue: {overdue}", style=theme.red),
    ]
    api.dashboard.set(items)


@subscribe(Startup)
def additional_setup(api: DooitAPI, _):
    custom_tree_borders(api, focus_border="round", dim_border="round")
    dim_unfocused(api, "70%")
