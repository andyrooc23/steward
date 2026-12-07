const form = document.querySelector('#add-task');
const input = document.querySelector('#title');
const message = document.querySelector('#message');
const add = document.querySelector('#add');
const refresh = document.querySelector('#refresh');
const quantity = document.querySelector('#quantity');
const taskButton = document.querySelector('#show-tasks');
const groceryButton = document.querySelector('#show-groceries');
let mode = 'tasks';
const drafts = {tasks: '', groceries: ''};
let busy = false;

async function api(path, options = {}) {
  const response = await fetch(`/api/v1${path}`, {
    ...options,
    headers: {'Content-Type': 'application/json', 'X-Steward-Client': 'local-web'},
  });
  if (!response.ok) {
    if (response.status === 409) throw new Error('This item changed in another tab. Refresh and try again.');
    throw new Error('Could not save or load your list. Check that Steward is running, then refresh.');
  }
  return response.json();
}

async function load() {
  const tasks = await api(`/${mode}`);
  const open = document.querySelector('#open-tasks');
  const done = document.querySelector('#done-tasks');
  open.replaceChildren();
  done.replaceChildren();
  for (const task of tasks) {
    const item = document.createElement('li');
    const label = document.createElement('label');
    const checkbox = document.createElement('input');
    checkbox.type = 'checkbox';
    checkbox.checked = Boolean(task.completed_at);
    checkbox.disabled = busy;
    checkbox.addEventListener('change', () => run(async () => {
      try {
        await api(`/${mode}/${task.id}`, {method: 'PATCH', body: JSON.stringify({
          completed: checkbox.checked, version: task.version,
        })});
      } catch (error) {
        checkbox.checked = Boolean(task.completed_at);
        throw error;
      }
      await load();
    }));
    const title = document.createElement('span');
    title.textContent = task.title;
    label.append(checkbox, title);
    if (task.quantity) {
      const amount = document.createElement('span');
      amount.className = 'quantity';
      amount.textContent = task.quantity;
      label.append(amount);
    }
    item.append(label);
    (task.completed_at ? done : open).append(item);
  }
  document.querySelector('#empty').hidden = open.children.length > 0;
}

async function run(action) {
  if (busy) return;
  busy = true;
  message.textContent = '';
  setDisabled(true);
  try { await action(); }
  catch (error) { message.textContent = error.message; }
  finally { busy = false; setDisabled(false); }
}

function setDisabled(disabled) {
  add.disabled = disabled;
  refresh.disabled = disabled;
  taskButton.disabled = disabled;
  groceryButton.disabled = disabled;
  document.querySelectorAll('input[type=checkbox]').forEach(box => { box.disabled = disabled; });
}

form.addEventListener('submit', event => {
  event.preventDefault();
  const title = input.value.trim();
  if (!title) { input.focus(); return; }
  run(async () => {
    const body = mode === 'groceries' ? {title, quantity: quantity.value.trim() || null} : {title};
    await api(`/${mode}`, {method: 'POST', body: JSON.stringify(body)});
    input.value = '';
    if (mode === 'groceries') quantity.value = '';
    await load();
    input.focus();
  });
});
refresh.addEventListener('click', () => run(load));
function switchList(nextMode) {
  if (busy || mode === nextMode) return;
  drafts[mode] = input.value;
  mode = nextMode;
  input.value = drafts[mode];
  const grocery = mode === 'groceries';
  taskButton.setAttribute('aria-pressed', String(!grocery));
  groceryButton.setAttribute('aria-pressed', String(grocery));
  document.querySelector('label[for=title]').textContent = grocery ? 'Add a grocery item' : 'Add a task';
  input.placeholder = grocery ? 'What do you need to pick up?' : 'What’s on your mind?';
  add.textContent = grocery ? 'Add item' : 'Add task';
  document.querySelector('#quantity-field').hidden = !grocery;
  document.querySelector('#open-heading').textContent = grocery ? 'To buy' : 'To do';
  document.querySelector('#done-heading').textContent = grocery ? 'Bought' : 'Completed';
  document.querySelector('#open-tasks').setAttribute('aria-label', grocery ? 'Items to buy' : 'Open tasks');
  document.querySelector('#done-tasks').setAttribute('aria-label', grocery ? 'Bought items' : 'Completed tasks');
  document.querySelector('#empty').textContent = grocery ? 'Your shopping list is clear. Add what you need.' : 'Nothing waiting. Add something when you need to.';
  document.querySelector('#open-tasks').replaceChildren();
  document.querySelector('#done-tasks').replaceChildren();
  document.querySelector('#empty').hidden = true;
  run(load);
}
taskButton.addEventListener('click', () => switchList('tasks'));
groceryButton.addEventListener('click', () => switchList('groceries'));
run(load);
