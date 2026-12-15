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
