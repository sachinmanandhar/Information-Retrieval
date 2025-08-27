// Publications Frontend Application
class PublicationsApp {
  constructor() {
    this.apiBaseUrl = "http://localhost:8000";
    this.currentPage = 1;
    this.pageSize = 10;
    this.currentSearch = "";
    this.currentAuthor = "";
    this.currentSort = "published_date";
    this.currentOrder = "desc";
    this.totalPublications = 0;
    this.totalPages = 0;

    // Configure Axios defaults
    axios.defaults.baseURL = this.apiBaseUrl;
    axios.defaults.timeout = 10000; // 10 seconds timeout
    axios.defaults.headers.common["Content-Type"] = "application/json";

    this.init();
  }

  init() {
    this.bindEvents();
    this.loadPublicationsCount();
    this.loadPublications();
  }

  bindEvents() {
    // Search functionality
    document.getElementById("search-btn").addEventListener("click", () => {
      this.currentSearch = document.getElementById("search-input").value.trim();
      this.currentPage = 1;
      this.loadPublications();
    });

    // Enter key in search input
    document
      .getElementById("search-input")
      .addEventListener("keypress", (e) => {
        if (e.key === "Enter") {
          this.currentSearch = e.target.value.trim();
          this.currentPage = 1;
          this.loadPublications();
        }
      });

    // Author filter
    document.getElementById("author-btn").addEventListener("click", () => {
      this.currentAuthor = document
        .getElementById("author-filter")
        .value.trim();
      this.currentPage = 1;
      this.loadPublications();
    });

    // Enter key in author filter
    document
      .getElementById("author-filter")
      .addEventListener("keypress", (e) => {
        if (e.key === "Enter") {
          this.currentAuthor = e.target.value.trim();
          this.currentPage = 1;
          this.loadPublications();
        }
      });

    // Sort buttons
    document.querySelectorAll("[data-sort]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        const sort = e.target.dataset.sort;
        const order = e.target.dataset.order;

        // Update active state
        document.querySelectorAll("[data-sort]").forEach((b) => {
          b.classList.remove("active");
          b.classList.remove("btn-primary");
          b.classList.add("btn-outline-primary");
        });
        e.target.classList.remove("btn-outline-primary");
        e.target.classList.add("btn-primary");

        this.currentSort = sort;
        this.currentOrder = order;
        this.currentPage = 1;
        this.loadPublications();
      });
    });

    // Page size buttons
    document.querySelectorAll("[data-size]").forEach((btn) => {
      btn.addEventListener("click", (e) => {
        const size = parseInt(e.target.dataset.size);

        // Update active state
        document.querySelectorAll("[data-size]").forEach((b) => {
          b.classList.remove("active");
          b.classList.remove("btn-secondary");
          b.classList.add("btn-outline-secondary");
        });
        e.target.classList.remove("btn-outline-secondary");
        e.target.classList.add("btn-secondary");

        this.pageSize = size;
        this.currentPage = 1;
        this.loadPublications();
      });
    });

    // Set initial active states
    document
      .querySelector('[data-sort="published_date"][data-order="desc"]')
      .classList.remove("btn-outline-primary");
    document
      .querySelector('[data-sort="published_date"][data-order="desc"]')
      .classList.add("btn-primary");
    document
      .querySelector('[data-size="10"]')
      .classList.remove("btn-outline-secondary");
    document.querySelector('[data-size="10"]').classList.add("btn-secondary");
  }

  async loadPublicationsCount() {
    try {
      const response = await axios.get("/publications/count");
      this.totalPublications = response.data.total_publications;
      document.getElementById("total-count").textContent =
        this.totalPublications.toLocaleString();
    } catch (error) {
      console.error("Error loading publications count:", error);
      this.handleAxiosError(error, "Failed to load publications count");
      document.getElementById("total-count").textContent = "Error";
    }
  }

  async loadPublications() {
    this.showLoading(true);
    this.hideNoResults();

    try {
      const params = {
        page: this.currentPage,
        size: this.pageSize,
        sort_by: this.currentSort,
        sort_order: this.currentOrder,
      };

      if (this.currentSearch) {
        params.search = this.currentSearch;
      }

      if (this.currentAuthor) {
        params.author = this.currentAuthor;
      }

      const response = await axios.get("/publications", { params });
      const data = response.data;

      // Update total pages for pagination
      this.totalPages = data.pagination.total_pages;

      this.renderPublications(data.publications);
      this.renderPagination(data.pagination);

      if (data.publications.length === 0) {
        this.showNoResults();
      }
    } catch (error) {
      console.error("Error loading publications:", error);
      this.handleAxiosError(
        error,
        "Failed to load publications. Please try again."
      );
    } finally {
      this.showLoading(false);
    }
  }

  handleAxiosError(error, defaultMessage) {
    let message = defaultMessage;

    if (error.response) {
      // Server responded with error status
      const status = error.response.status;
      const data = error.response.data;

      switch (status) {
        case 400:
          message = data.detail || "Bad request. Please check your parameters.";
          break;
        case 404:
          message = "Publications not found.";
          break;
        case 500:
          message = "Server error. Please try again later.";
          break;
        default:
          message = `Error ${status}: ${
            data.detail || "Something went wrong."
          }`;
      }
    } else if (error.request) {
      // Request was made but no response received
      message =
        "No response from server. Please check if the backend is running.";
    } else {
      // Something else happened
      message = error.message || defaultMessage;
    }

    this.showError(message);
  }

  renderPublications(publications) {
    const container = document.getElementById("publications-container");

    if (publications.length === 0) {
      container.innerHTML = "";
      return;
    }

    const publicationsHTML = publications
      .map(
        (pub, index) => `
            <div class="publication-card">
                <h5 class="publication-title" onclick="app.showPublicationModal(${index})">
                    ${this.escapeHtml(pub.title)}
                </h5>
                <div class="publication-authors">
                    <i class="fas fa-users me-1"></i>
                    ${pub.authors
                      .map((author) => this.escapeHtml(author))
                      .join(", ")}
                </div>
                <div class="publication-date">
                    <i class="fas fa-calendar-alt me-1"></i>
                    ${this.escapeHtml(pub.published_date)}
                </div>
                <div class="publication-abstract">
                    ${this.escapeHtml(pub.abstract)}
                </div>
                <div class="publication-link">
                    <i class="fas fa-link me-1"></i>
                    <a href="${this.escapeHtml(
                      pub.link
                    )}" target="_blank" class="text-decoration-none">
                        ${this.escapeHtml(pub.link)}
                    </a>
                </div>
            </div>
        `
      )
      .join("");

    container.innerHTML = publicationsHTML;
  }

  renderPagination(pagination) {
    const paginationContainer = document.getElementById("pagination");
    const { page, total_pages } = pagination;

    if (total_pages <= 1) {
      paginationContainer.innerHTML = "";
      return;
    }

    let paginationHTML = "";

    // Previous button
    paginationHTML += `
            <li class="page-item ${page === 1 ? "disabled" : ""}">
                <a class="page-link" href="#" onclick="app.goToPage(${
                  page - 1
                })" ${page === 1 ? 'tabindex="-1" aria-disabled="true"' : ""}>
                    <i class="fas fa-chevron-left"></i>
                </a>
            </li>
        `;

    // Page numbers
    const startPage = Math.max(1, page - 2);
    const endPage = Math.min(total_pages, page + 2);

    if (startPage > 1) {
      paginationHTML += `
                <li class="page-item">
                    <a class="page-link" href="#" onclick="app.goToPage(1)">1</a>
                </li>
            `;
      if (startPage > 2) {
        paginationHTML +=
          '<li class="page-item disabled"><span class="page-link">...</span></li>';
      }
    }

    for (let i = startPage; i <= endPage; i++) {
      paginationHTML += `
                <li class="page-item ${i === page ? "active" : ""}">
                    <a class="page-link" href="#" onclick="app.goToPage(${i})">${i}</a>
                </li>
            `;
    }

    if (endPage < total_pages) {
      if (endPage < total_pages - 1) {
        paginationHTML +=
          '<li class="page-item disabled"><span class="page-link">...</span></li>';
      }
      paginationHTML += `
                <li class="page-item">
                    <a class="page-link" href="#" onclick="app.goToPage(${total_pages})">${total_pages}</a>
                </li>
            `;
    }

    // Next button
    paginationHTML += `
            <li class="page-item ${page === total_pages ? "disabled" : ""}">
                <a class="page-link" href="#" onclick="app.goToPage(${
                  page + 1
                })" ${
      page === total_pages ? 'tabindex="-1" aria-disabled="true"' : ""
    }>
                    <i class="fas fa-chevron-right"></i>
                </a>
            </li>
        `;

    paginationContainer.innerHTML = paginationHTML;
  }

  goToPage(page) {
    // Remove the validation that was preventing pagination from working
    // if (page < 1 || page > this.totalPages) return;

    console.log(`Navigating to page ${page}`); // Debug log

    this.currentPage = page;
    this.loadPublications();

    // Scroll to top of publications
    document.getElementById("publications-container").scrollIntoView({
      behavior: "smooth",
    });
  }

  showPublicationModal(index) {
    // This would show a modal with full publication details
    // For now, we'll just scroll to the publication
    const publications = document.querySelectorAll(".publication-card");
    if (publications[index]) {
      publications[index].scrollIntoView({ behavior: "smooth" });
    }
  }

  showLoading(show) {
    const loading = document.getElementById("loading");
    if (show) {
      loading.classList.remove("d-none");
    } else {
      loading.classList.add("d-none");
    }
  }

  showNoResults() {
    document.getElementById("no-results").classList.remove("d-none");
  }

  hideNoResults() {
    document.getElementById("no-results").classList.add("d-none");
  }

  showError(message) {
    const container = document.getElementById("publications-container");
    container.innerHTML = `
            <div class="alert alert-danger" role="alert">
                <i class="fas fa-exclamation-triangle me-2"></i>
                <strong>Error:</strong> ${message}
                <hr>
                <small class="text-muted">
                    Make sure your FastAPI backend is running on http://localhost:8000
                </small>
            </div>
        `;
  }

  escapeHtml(text) {
    const div = document.createElement("div");
    div.textContent = text;
    return div.innerHTML;
  }

  // Utility method to update URL with current state
  updateURL() {
    const params = new URLSearchParams();
    if (this.currentPage > 1) params.set("page", this.currentPage);
    if (this.pageSize !== 10) params.set("size", this.pageSize);
    if (this.currentSearch) params.set("search", this.currentSearch);
    if (this.currentAuthor) params.set("author", this.currentAuthor);
    if (this.currentSort !== "published_date")
      params.set("sort", this.currentSort);
    if (this.currentOrder !== "desc") params.set("order", this.currentOrder);

    const newURL = params.toString()
      ? `?${params.toString()}`
      : window.location.pathname;
    window.history.pushState({}, "", newURL);
  }

  // Utility method to load state from URL
  loadStateFromURL() {
    const params = new URLSearchParams(window.location.search);

    if (params.has("page")) this.currentPage = parseInt(params.get("page"));
    if (params.has("size")) this.pageSize = parseInt(params.get("size"));
    if (params.has("search")) {
      this.currentSearch = params.get("search");
      document.getElementById("search-input").value = this.currentSearch;
    }
    if (params.has("author")) {
      this.currentAuthor = params.get("author");
      document.getElementById("author-filter").value = this.currentAuthor;
    }
    if (params.has("sort")) this.currentSort = params.get("sort");
    if (params.has("order")) this.currentOrder = params.get("order");
  }
}

// Initialize the application when DOM is loaded
document.addEventListener("DOMContentLoaded", () => {
  window.app = new PublicationsApp();
});

// Handle browser back/forward buttons
window.addEventListener("popstate", () => {
  if (window.app) {
    window.app.loadStateFromURL();
    window.app.loadPublications();
  }
});
