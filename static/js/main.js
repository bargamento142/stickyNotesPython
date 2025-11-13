document.addEventListener('DOMContentLoaded', function() {
  const collapsedInput = document.getElementById('note-collapsed-input');
  const expandedNote = document.getElementById('expanded-note');
  const collapsedNote = document.getElementById('collapsed-note');

  collapsedInput.addEventListener('focus', function() {
    collapsedNote.classList.add('d-none');
    expandedNote.classList.remove('d-none');
    expandedNote.querySelector('textarea').focus();
  });

  document.addEventListener('click', function(event) {
    if (!document.getElementById('add-note-form').contains(event.target)) {
      collapsedNote.classList.remove('d-none');
      expandedNote.classList.add('d-none');
    }
  });
});
