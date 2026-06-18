const FORM_ID = 'review-form'
const STATUS_ACCEPT = 'accept'
const STATUS_BAN = 'ban'

const scoreInput = document.getElementById('score-input')
const blockCheckbox = document.getElementById('block')
const maxValue = scoreInput.getAttribute('maxValue')
const reviewFormSubmit = document.getElementById('review-form-submit')

function updateStatus(status) {
  if (status === STATUS_ACCEPT) {
    scoreInput.value = maxValue;
    scoreInput.setAttribute('disabled', null)
    scoreInput.removeAttribute('disabled')
  } else {
    scoreInput.value = 0;
    scoreInput.setAttribute('disabled', 'true')
  }

  if (status !== '*') {
    blockCheckbox.checked = (status !== STATUS_BAN)
  }
}

function trySubmitForm() {
  const form = document.forms[FORM_ID]
  if (form.status.value === '') {
    alert('Выберите зачтено/не зачтено')
  } else {
    form.submit()
  }
}

reviewFormSubmit.addEventListener('click', trySubmitForm)
if (document.forms[FORM_ID].status.value !== 'accept') {
  updateStatus('*')
}
