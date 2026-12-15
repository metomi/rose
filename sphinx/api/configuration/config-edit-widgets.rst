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
