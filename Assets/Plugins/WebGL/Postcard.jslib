mergeInto(LibraryManager.library, {
  SavePostcard: function (ptr, count, name) {
    const url = URL.createObjectURL(new Blob([HEAPU8.slice(ptr, ptr + count)], {type: "image/png"}));
    const a = document.createElement("a");
    a.href = url;
    a.download = UTF8ToString(name);
    a.click();
    setTimeout(function () { URL.revokeObjectURL(url); }, 2500);
  }
});
