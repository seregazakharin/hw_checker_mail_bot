const form = document.getElementById('filters')
const resetButton = document.getElementById('filters-reset')
const semesterSelect = document.getElementById('semester-select')

resetButton.addEventListener('click', () => form.reset())
semesterSelect.addEventListener('change', (ev) => {
  location.href = `/teacher?semester=${ev.target.value}`
})
