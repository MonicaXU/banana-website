const cartBtn = document.getElementById('cartBtn');
const addButtons = document.querySelectorAll('.add-to-cart');
const feedbackForm = document.getElementById('feedbackForm');
const feedbackList = document.getElementById('feedbackList');
const feedbackMessage = document.getElementById('feedbackMessage');

const storageKey = 'bananaBlissFeedback';
const defaultFeedback = [
  {
    name: 'Mia',
    product: 'Golden Banana Box',
    rating: 5,
    comment: 'The bananas arrived perfectly ripe and tasted amazing.',
    createdAt: '2026-04-30T11:19:17',
  },
  {
    name: 'Jordan',
    product: 'Smoothie Banana Bundle',
    rating: 5,
    comment: 'I use the smoothie bundle every week. Super convenient.',
    createdAt: '2026-04-30T11:19:17',
  },
  {
    name: 'Alex',
    product: 'Banana Family Crate',
    rating: 5,
    comment: 'Great for my café. Easy ordering and reliable delivery.',
    createdAt: '2026-04-30T11:19:17',
  },
];

let count = 0;

const updateCart = () => {
  cartBtn.innerHTML = `Cart <span id="cartCount">${count}</span>`;
};

const renderStars = (rating) => '★'.repeat(rating) + '☆'.repeat(5 - rating);

const formatDate = (value) => {
  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return 'Recently';
  }

  return date.toLocaleDateString(undefined, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  });
};

const getSavedFeedback = () => {
  const raw = localStorage.getItem(storageKey);

  if (!raw) {
    localStorage.setItem(storageKey, JSON.stringify(defaultFeedback));
    return defaultFeedback;
  }

  try {
    return JSON.parse(raw);
  } catch (error) {
    localStorage.setItem(storageKey, JSON.stringify(defaultFeedback));
    return defaultFeedback;
  }
};

const saveFeedback = (items) => {
  localStorage.setItem(storageKey, JSON.stringify(items));
};

const renderFeedback = (items) => {
  feedbackList.innerHTML = '';

  if (!items.length) {
    const emptyState = document.createElement('p');
    emptyState.className = 'feedback-copy';
    emptyState.textContent = 'No customer comments yet. Be the first to post one.';
    feedbackList.appendChild(emptyState);
    return;
  }

  items.forEach((item) => {
    const article = document.createElement('article');
    article.className = 'feedback-item';

    const top = document.createElement('div');
    top.className = 'feedback-item-top';

    const identity = document.createElement('div');
    const name = document.createElement('h4');
    name.textContent = item.name;

    const meta = document.createElement('small');
    meta.className = 'feedback-meta';
    meta.textContent = formatDate(item.createdAt);

    identity.append(name, meta);

    const stars = document.createElement('div');
    stars.className = 'feedback-stars';
    stars.setAttribute('aria-label', `${item.rating} out of 5 stars`);
    stars.textContent = renderStars(item.rating);

    top.append(identity, stars);

    const product = document.createElement('p');
    product.className = 'feedback-product';
    product.textContent = item.product;

    const comment = document.createElement('p');
    comment.textContent = item.comment;

    article.append(top, product, comment);
    feedbackList.appendChild(article);
  });
};

const loadFeedback = () => {
  renderFeedback(getSavedFeedback());
  feedbackMessage.textContent = 'Comments are saved locally in this browser for static hosting.';
};

addButtons.forEach((button) => {
  button.addEventListener('click', () => {
    count += 1;
    updateCart();
    alert(`${button.dataset.product} added to cart!`);
  });
});

feedbackForm.addEventListener('submit', (event) => {
  event.preventDefault();

  const formData = new FormData(feedbackForm);
  const payload = {
    name: formData.get('customerName').toString().trim(),
    product: formData.get('productName').toString().trim(),
    rating: Number(formData.get('rating')),
    comment: formData.get('comment').toString().trim(),
    createdAt: new Date().toISOString(),
  };

  if (!payload.name || !payload.product || !payload.comment) {
    feedbackMessage.textContent = 'Please fill in all fields.';
    return;
  }

  const items = getSavedFeedback();
  items.unshift(payload);
  saveFeedback(items);
  feedbackForm.reset();
  feedbackMessage.textContent = 'Thanks! Your feedback was saved in this browser.';
  renderFeedback(items);
});

updateCart();
loadFeedback();
