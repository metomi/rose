Rose Config-Edit Value Widgets
==============================

Widgets available to use for controlling settings values in
:ref:`command-rose-config-edit`.
An appropriate widget is picked based on the declared :rose:conf:`type` of the
setting, but this may be overridden with the
:rose:conf:`widget[gui-application]` metadata option.

.. autoclass:: metomi.rose.config_editor.valuewidget.booltoggle.BoolToggleValueWidget
.. image:: img/bool-widget.png
    :alt: Boolean toggle button widget.

.. autoclass:: metomi.rose.config_editor.valuewidget.character.QuotedTextValueWidget
.. image:: img/quoted-widget.png
    :alt: Text entry widget not showing quotes.

.. autoclass:: metomi.rose.config_editor.valuewidget.choice.ChoicesValueWidget
.. image:: img/choices-widget.png
    :alt: Widget with an included column of choices with checkboxes.
          Checked items are included in the included column.
          In the second example custom values can be provided.
          In the third example enabling temp also enables air_temp and surface_temp.
          In the fourth example enabling ALL enables all other choices.

.. autoclass:: metomi.rose.config_editor.valuewidget.combobox.ComboBoxValueWidget
.. image:: img/dropdown-widget.png
    :alt: Dropdown selector box widget.

.. autoclass:: metomi.rose.config_editor.valuewidget.files.FileChooserValueWidget

.. autoclass:: metomi.rose.config_editor.valuewidget.files.FileEditorValueWidget

.. autoclass:: metomi.rose.config_editor.valuewidget.intspin.IntSpinButtonValueWidget
.. image:: img/dropdown-widget.png
    :alt: Numeric entry box widget.

.. autoclass:: metomi.rose.config_editor.valuewidget.meta.MetaValueWidget

.. autoclass:: metomi.rose.config_editor.valuewidget.radiobuttons.RadioButtonsValueWidget
.. image:: img/radiobuttons-widget.png
    :alt: Radio button widget.

.. autoclass:: metomi.rose.config_editor.valuewidget.source.SourceValueWidget

.. autoclass:: metomi.rose.config_editor.valuewidget.text.RawValueWidget
.. image:: img/raw-widget.png
    :alt: Raw text input widget.

.. autoclass:: metomi.rose.config_editor.valuewidget.text.TextMultilineValueWidget
.. image:: img/multiline-raw-widget.png
    :alt: Raw multi-line text input widget.

.. autoclass:: metomi.rose.config_editor.valuewidget.valuehints.HintsValueWidget
.. image:: img/value-hints-widget.png
    :alt: Text entry widget with value hints.
