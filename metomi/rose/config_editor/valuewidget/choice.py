# Copyright (C) British Crown (Met Office) & Contributors.
# This file is part of Rose, a framework for meteorological suites.
#
# Rose is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# Rose is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with Rose. If not, see <http://www.gnu.org/licenses/>.
# -----------------------------------------------------------------------------

import ast
import shlex

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk

import metomi.rose.config_editor
import metomi.rose.gtk.choice
import metomi.rose.gtk.dialog
import metomi.rose.opt_parse
import metomi.rose.variable

from functools import cmp_to_key


class ChoicesValueWidget(Gtk.Box):
    """A complex widget for selecting a subset of available choices.

    Arguments are standard, except for the custom arg_str argument,
    set in the metadata. In this case we take a shell command-like
    syntax:

    NAME
        metomi.rose.config_editor.valuewidget.choice.ChoicesValueWidget

    SYNOPSIS
        metomi.rose...Widget [OPTIONS] [CUSTOM_CHOICE_HINT ...]

    DESCRIPTION
        Represent available choices as a widget.
        Multiple choices may be chosen,
        and will be stored as a comma-delimited or python list.

    OPTIONS
        --all-group=CHOICE
            A special choice that implies all other choices.
            For example: ALL, STANDARD

            ``--guess-groups`` must also be used for this to have any effect,
            and the specified choice should be included in the ``--choices``
            list to be discoverable.

            The dependent values are **not** included in the stored variable,
            so downstream code should enable them itself.

        --choices=CHOICES
            Add a comma-delimited list of choice(s) to the list of
            available choices for the widget.
            This option can be used repeatedly.

        --editable
            Allow custom choices to be entered that are not in choices.
            Value hints can be specified with CUSTOM_CHOICE_HINT.

        --format=FORMAT
            Specify a different format to convert the list of included choices
            into the variable value.

            The only supported format is "python" which outputs the result of
            repr(my_list) - e.g. VARIABLE=["A", "B"]. If not specified, the
            format will default to rose array standard e.g. VARIABLE=A, B.

        --guess-groups
            Visually enable dependent choices when a choice is enabled.
            Inter-choice dependencies are guessed based on the choice name
            containing an enabled choice's name as a substring.

            While they are displayed as ticked, the dependent choices **are not
            stored in the list of choices**.
            Downstream code should interpret the presence of a grouping choice
            name to mean the same as enabling all the choices individually.

            For example, this would guess that including "WIND" would also
            include "wind_speed" and "wind_direction" and display as such,
            though only "wind" would actually be stored in the configuration.

        CUSTOM_CHOICE_HINT
            Optional custom choice hints for the user,
            valid with ``--editable``.
            These are displayed as options in a dropdown.

    EXAMPLES
        Specify choices with the ``--choices`` option::

            [template variables=my_choices]
            description=A variable using a choice widget.
            length=:
            widget[rose-config-edit]=rose.config_editor.valuewidget.choice.ChoicesValueWidget
                                    =--choices=apple,pear,grapefruit

        This produces a widget allowing selecting choices from a pre-defined
        list. The choices are stored as a comma-separated array. Choices can be
        deselected either by unchecking the checkbox or by right-clicking and
        selecting "Remove from list".

        If you want to also allow custom values you can use the ``--editable``
        option. This allows inputting custom values, for which hints can be
        provided as whitespace separated positional arguments::

            [template variables=my_editable_choices]
            description=A python list variable using an editable choice widget.
            type=python_list
            widget[rose-config-edit]=rose.config_editor.valuewidget.choice.ChoicesValueWidget
                                    =--format=python
                                    =--choices=apple,pear,grapefruit
                                    =--editable
                                    =banana blackberry dragonfruit
                                    =pineapple strawberry satsuma

        The ``--guess-groups`` option can be used to visually enable dependent
        choices. This is useful for having an easy option of enabling a whole
        category of choices, while still allowing fine-grained control when
        needed. For example::

            [template variables=my_grouped_choices]
            description=Guessing grouping within a choice widget.
            length=:
            widget[rose-config-edit]=rose.config_editor.valuewidget.choice.ChoicesValueWidget
                                    =--choices=temp,air_temp,surface_temp,wind,wind_speed,wind_direction
                                    =--guess-groups
        
        The ``--all-group`` option can be used in conjunction with
        ``--guess-groups`` to specify a choice that implies all others.
        This is useful for providing an option to enable all choices or to
        provide a standard list of choices::

            [template variables=my_choices_all]
            description=An ALL choice that implies all listed choices.
            length=:
            widget[rose-config-edit]=rose.config_editor.valuewidget.choice.ChoicesValueWidget
                                    =--all-group=ALL
                                    =--choices=ALL,apple,grapefruit,pear
                                    =--guess-groups
    """

    OPTIONS = {
        "all_group": [
            ["--all-group"],
            {"action": "store", "metavar": "CHOICE"},
        ],
        "choices": [
            ["--choices"],
            {"action": "append", "default": None, "metavar": "CHOICE"},
        ],
        "editable": [
            ["--editable"],
            {"action": "store_true", "default": False},
        ],
        "format": [["--format"], {"action": "store", "metavar": "FORMAT"}],
        "guess_groups": [
            ["--guess-groups"],
            {"action": "store_true", "default": False},
        ],
    }

    def __init__(self, value, metadata, set_value, hook, arg_str=None):
        super(ChoicesValueWidget, self).__init__(homogeneous=False, spacing=0)
        self.value = value
        self.metadata = metadata
        self.set_value = set_value
        self.hook = hook

        self.opt_parser = metomi.rose.opt_parse.RoseOptionParser()
        self.opt_parser.OPTIONS = self.OPTIONS
        self.opt_parser.add_my_options(*list(self.OPTIONS.keys()))
        opts, args = self.opt_parser.parse_args(shlex.split(arg_str))
        self.all_group = opts.all_group
        self.groups = []
        if opts.choices is not None:
            for choices in opts.choices:
                self.groups.extend(metomi.rose.variable.array_split(choices))
        self.should_edit = opts.editable
        self.value_format = opts.format
        self.should_guess_groups = opts.guess_groups
        self.hints = list(args)

        self.should_show_kinship = self._calc_should_show_kinship()
        list_vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        list_vbox.show()
        self._listview = metomi.rose.gtk.choice.ChoicesListView(
            self._set_value_listview,
            self._get_value_values,
            self._handle_search,
        )
        self._listview.show()
        list_frame = Gtk.Frame()
        list_frame.show()
        list_frame.add(self._listview)
        list_vbox.pack_start(list_frame, expand=True, fill=True, padding=0)
        self.pack_start(list_vbox, expand=True, fill=True, padding=0)
        tree_vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        tree_vbox.show()
        self._treeview = metomi.rose.gtk.choice.ChoicesTreeView(
            self._set_value_treeview,
            self._get_value_values,
            self._get_available_values,
            self._get_groups,
            self._get_is_implicit,
        )
        self._treeview.show()
        tree_frame = Gtk.Frame()
        tree_frame.show()
        tree_frame.add(self._treeview)
        tree_vbox.pack_start(tree_frame, expand=True, fill=True, padding=0)
        if self.should_edit:
            add_widget = self._get_add_widget()
            tree_vbox.pack_end(add_widget, expand=False, fill=False, padding=0)
        self.pack_start(tree_vbox, expand=True, fill=True, padding=0)
        self._listview.connect("focus-in-event", self.hook.trigger_scroll)
        self._treeview.connect("focus-in-event", self.hook.trigger_scroll)
        self.grab_focus = lambda: self.hook.get_focus(self._listview)

    def _handle_search(self, name):
        return False

    def _get_add_widget(self):
        add_hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        add_entry = Gtk.ComboBoxText.new_with_entry()
        add_entry.connect("changed", self._handle_combo_changed)
        add_entry.get_child().connect(
            "key-press-event",
            lambda w, e: self._handle_text_choice(add_entry, e),
        )
        add_entry.set_tooltip_text(
            metomi.rose.config_editor.CHOICE_TIP_ENTER_CUSTOM
        )
        add_entry.show()
        for hint in self.hints:
            add_entry.append_text(hint)
        add_hbox.pack_end(add_entry, expand=True, fill=True, padding=0)
        add_hbox.show()
        return add_hbox

    def _handle_combo_changed(self, comboboxtext):
        text = comboboxtext.get_active_text()
        if text is None or text not in self.hints:
            return False
        if comboboxtext.get_child().is_focus():
            # Probably typing. Wait for positive activation.
            return False
        self._add_custom_choice(comboboxtext, text)

    def _handle_text_choice(self, comboboxtext, event):
        if Gdk.keyval_name(event.keyval) in ["Return", "KP_Enter"]:
            self._add_custom_choice(
                comboboxtext, comboboxtext.get_active_text()
            )
        return False

    def _add_custom_choice(self, comboboxtext, new_name):
        if not new_name:
            text = metomi.rose.config_editor.ERROR_BAD_NAME.format("''")
            title = metomi.rose.config_editor.DIALOG_TITLE_ERROR
            metomi.rose.gtk.dialog.run_dialog(
                metomi.rose.gtk.dialog.DIALOG_TYPE_ERROR, text, title
            )
            return False
        new_values = (
            self._get_value_values() + [comboboxtext.get_active_text()])
        self._format_and_set_value(" ".join(new_values))
        self._listview.refresh()
        self._treeview.refresh()

    def _get_value_values(self):
        if self.value_format == "python":
            try:
                values = list(ast.literal_eval(self.value))
            except (SyntaxError, TypeError, ValueError):
                values = []
            return values
        return metomi.rose.variable.array_split(self.value)

    def _get_available_values(self):
        return self.groups

    def _calc_should_show_kinship(self):
        """Calculate whether to show parent-child relationships.

        Do not show any if any group has more than one parent group.

        """
        for group in self.groups:
            grpset = set(group)
            if len([g for g in self.groups if set(g).issubset(grpset)]) > 1:
                return False
        return True

    def _get_groups(self, name, names):
        if self.all_group is not None:
            default_groups = [self.all_group]
        default_groups = []
        if not self.should_guess_groups or not self.should_show_kinship:
            return default_groups
        ok_groups = [n for n in names if set(n).issubset(name) and n != name]
        ok_groups.sort(
            key=cmp_to_key(
                lambda x, y: set(x).issubset(y) - set(y).issubset(x)
            )
        )
        for group in default_groups:
            if group in ok_groups:
                ok_groups.remove(group)
        return default_groups + ok_groups

    def _get_is_implicit(self, name):
        if not self.should_guess_groups:
            return False
        values = self._get_value_values()
        if self.all_group in values:
            return True
        return any(
            group in values and set(group).issubset(name) and (group != name)
            for group in self.groups
        )

    def _set_value_listview(self, new_value):
        if new_value != self.value:
            self._format_and_set_value(new_value)
        self._treeview.refresh()

    def _set_value_treeview(self, new_value):
        if new_value != self.value:
            self._format_and_set_value(new_value)
        self._listview.refresh()

    def _format_and_set_value(self, new_value):
        if self.value_format == "python":
            new_value = repr(shlex.split(new_value))
        else:
            new_value = metomi.rose.variable.array_join(
                metomi.rose.variable.array_split(new_value))
        self.value = new_value
        self.set_value(new_value)
