Rose Config-Edit Value Widgets
==============================

Widgets available to use for controlling settings values in
:ref:`command-rose-config-edit`.
An appropriate widget is picked based on the declared
:rose:conf:`rose-meta.conf[SETTING]type` of the setting, but this may be
overridden with the :rose:conf:`rose-meta.conf[SETTING]widget[gui-application]`
metadata option.

.. autoclass:: metomi.rose.config_editor.valuewidget.array.python_list.PythonListValueWidget
.. image:: img/python-list-widget.png
    :alt: List widget containing python literal values.
          It has controls for adding, removing, and re-ordering values.

.. autoclass:: metomi.rose.config_editor.valuewidget.array.spaced_list.SpacedListValueWidget
.. image:: img/spaced-list-widget.png
    :alt: List widget of plain values.
          It has controls for adding, removing, and re-ordering values.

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
.. image:: img/file-chooser-widget.png
    :alt: File path entry with buttons for opening a file chooser
          and editing the specified file.

.. autoclass:: metomi.rose.config_editor.valuewidget.intspin.IntSpinButtonValueWidget
.. image:: img/int-spinbox-widget.png
    :alt: Numeric entry box widget.

.. autoclass:: metomi.rose.config_editor.valuewidget.meta.MetaValueWidget
.. image:: img/meta-widget.png
    :alt: Text entry widget with apply button.

.. autoclass:: metomi.rose.config_editor.valuewidget.radiobuttons.RadioButtonsValueWidget
.. image:: img/radiobuttons-widget.png
    :alt: Radio button widget.

.. autoclass:: metomi.rose.config_editor.valuewidget.text.RawValueWidget
.. image:: img/raw-widget.png
    :alt: Raw text input widget.

.. autoclass:: metomi.rose.config_editor.valuewidget.text.TextMultilineValueWidget
.. image:: img/multiline-raw-widget.png
    :alt: Raw multi-line text input widget.

.. autoclass:: metomi.rose.config_editor.valuewidget.valuehints.HintsValueWidget
.. image:: img/value-hints-widget.png
    :alt: Text entry widget with value hints.
