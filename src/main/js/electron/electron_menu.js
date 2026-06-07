function buildMenuTemplate(actions) {
  return [{
    label: "DAVE",
    submenu: [
      { label: "About DAVE", click: actions.showAbout },
      { type: "separator" },
      { label: "Quit", accelerator: "Command+Q", click: actions.quit },
    ],
  }, {
    label: "Edit",
    submenu: [
      { label: "Copy", accelerator: "CmdOrCtrl+C", role: "copy" },
      { label: "Paste", accelerator: "CmdOrCtrl+V", role: "paste" },
    ],
  }];
}


module.exports = {
  buildMenuTemplate: buildMenuTemplate,
};
