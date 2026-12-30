(function (w) {
  var e = w.element.createElement, C = w.components, B = w.blockEditor;
  w.blocks.registerBlockType('a7/section', {
    edit: function (p) {
      return e('div', B.useBlockProps(),
        e(B.InspectorControls, null, e(C.PanelBody, { title: 'Ledger section' },
          e(C.SelectControl, { label: 'Section', value: p.attributes.name, options: window.a7Sections.map(function (n) { return { label: n.replace(/_/g, ' '), value: n }; }), onChange: function (v) { p.setAttributes({ name: v }); } }),
          e(C.TextareaControl, { label: 'Introduction (page heading only)', value: p.attributes.text, onChange: function (v) { p.setAttributes({ text: v }); } }))),
        e(C.Disabled, null, e(w.serverSideRender, { block: 'a7/section', attributes: p.attributes })));
    },
    save: function () { return null; }
  });
})(window.wp);
