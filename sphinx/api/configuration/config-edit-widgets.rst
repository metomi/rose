Rose Config-Edit Value Widgets
==============================

TODO: Finish writing descriptions for other widgets.

.. autoclass:: metomi.rose.config_editor.valuewidget.booltoggle.BoolToggleValueWidget
.. autoclass:: metomi.rose.config_editor.valuewidget.character.QuotedTextValueWidget
.. autoclass:: metomi.rose.config_editor.valuewidget.choice.ChoicesValueWidget

Allows selecting a subset of choices from available choices, optionally allowing custom values too.
For example::

    [template variables=my_choices]
    description=A variable using a choice widget.
    length=:
    widget[rose-config-edit]=rose.config_editor.valuewidget.choice.ChoicesValueWidget
                            =--choices=apple,pear,grapefruit

This produces a widget allowing selecting choices from a pre-defined list.
The choices are stored as a comma-separated array.
Choices can be deselected either by unchecking the checkbox or
by right-clicking and selecting "Remove from list".

If you want to also allow custom values you can use the ``--editable`` option.
This allows inputting custom values, for which hints can be provided as
whitespace separated positional arguments::

    [template variables=my_editable_choices]
    description=A python list variable using an editable choice widget.
    type=python_list
    widget[rose-config-edit]=rose.config_editor.valuewidget.choice.ChoicesValueWidget
                            =--format=python
                            =--choices=apple,pear,grapefruit
                            =--editable
                            =banana blackberry dragonfruit

.. image:: img/choices-widget.png
    :alt: Widget with an included column of choices with checkboxes.
          Checked items are included in the included column.
          In the second example custom values can be provided.

.. autoclass:: metomi.rose.config_editor.valuewidget.combobox.ComboBoxValueWidget
.. autoclass:: metomi.rose.config_editor.valuewidget.files.FileChooserValueWidget
.. autoclass:: metomi.rose.config_editor.valuewidget.files.FileEditorValueWidget
.. autoclass:: metomi.rose.config_editor.valuewidget.intspin.IntSpinButtonValueWidget
.. autoclass:: metomi.rose.config_editor.valuewidget.meta.MetaValueWidget
.. autoclass:: metomi.rose.config_editor.valuewidget.radiobuttons.RadioButtonsValueWidget
.. autoclass:: metomi.rose.config_editor.valuewidget.source.SourceValueWidget
.. autoclass:: metomi.rose.config_editor.valuewidget.text.RawValueWidget
.. autoclass:: metomi.rose.config_editor.valuewidget.text.TextMultilineValueWidget
.. autoclass:: metomi.rose.config_editor.valuewidget.valuehints.HintsValueWidget
