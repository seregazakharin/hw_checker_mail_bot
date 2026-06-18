const semesterSelect = document.getElementById('semester-select')

semesterSelect.addEventListener('change', (v) => {
  location.href = "/courses?semester_id=" + v.target.value
})

function popup(name) {
  var popup = document.getElementById(name);
  if (popup.style.display != "block") {
    var form_elements = popup.children[0].elements;
    if (form_elements.score) {
      form_elements.score.focus();
    } else {
      form_elements.comment.focus();
    }
  }
  popup.style.display="block";
}
