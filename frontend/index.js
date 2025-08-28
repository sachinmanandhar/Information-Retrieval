// Publications Frontend Application
class PublicationsApp {
  constructor() {
    this.apiBaseUrl = "http://localhost:8000";
    this.currentPage = 1;
    this.pageSize = 10;
    this.currentSort = "published_date";
    this.currentOrder = "desc";
    this.totalPublications = 0;
    this.totalPages = 0;

    // Search engine state
    this.isIntelligentSearchActive = false;
    this.currentSearchQuery = "";
    this.searchResults = [];
    this.searchResultsLimit = 50;

    // Configure Axios defaults
    axios.defaults.baseURL = this.apiBaseUrl;
    axios.defaults.timeout = 10000; // 10 seconds timeout
    axios.defaults.headers.common["Content-Type"] = "application/json";

    this.init();
  }

  init() {
    this.bindEvents();
    this.loadPublications();
  }

  bindEvents() {
    // Intelligent search functionality
    document
      .getElementById("intelligent-search-btn")
      .addEventListener("click", () => {
        this.performIntelligentSearch();
      });

    // Enter key in intelligent search input
    document
      .getElementById("intelligent-search-input")
      .addEventListener("keypress", (e) => {
        if (e.key === "Enter") {
          this.performIntelligentSearch();
        }
      });

    // Clear search button
    document
      .getElementById("clear-search-btn")
      .addEventListener("click", () => {
        this.clearIntelligentSearch();
      });

    // Show all publications button
    document
      .getElementById("show-all-publications-btn")
      .addEventListener("click", () => {
        this.showAllPublications();
      });

    // Search results limit change
    document
      .getElementById("search-results-limit")
      .addEventListener("change", (e) => {
        this.searchResultsLimit = parseInt(e.target.value);
        if (this.isIntelligentSearchActive && this.currentSearchQuery) {
          this.performIntelligentSearch();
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

  async performIntelligentSearch() {
    const query = document
      .getElementById("intelligent-search-input")
      .value.trim();

    if (!query) {
      alert("Please enter a search query");
      return;
    }

    this.showLoading(true);
    this.currentSearchQuery = query;
    this.isIntelligentSearchActive = true;

    try {
      const response = await axios.get("/search", {
        params: {
          q: query,
          top_k: this.searchResultsLimit,
          min_similarity: 0.01,
        },
      });

      const data = response.data;
      this.searchResults = data.results;

      // Display search results
      this.displaySearchResults(data);

      // Show search summary
      this.showSearchSummary(data.search_stats);
    } catch (error) {
      console.error("Intelligent search failed:", error);
      this.handleAxiosError(
        error,
        "Intelligent search failed. Please try again."
      );
    } finally {
      this.showLoading(false);
    }
  }

  displaySearchResults(data) {
    const container = document.getElementById("publications-container");

    if (data.results.length === 0) {
      container.innerHTML = `
        <div class="text-center">
          <i class="fas fa-search fa-3x text-muted mb-3"></i>
          <h4 class="text-muted">No publications found</h4>
          <p class="text-muted">Try adjusting your search terms.</p>
        </div>
      `;
      return;
    }

    const resultsHTML = data.results
      .map(
        (result, index) => `
      <div class="publication-card search-result">
        <div class="d-flex justify-content-between align-items-start mb-2">
          <h5 class="publication-title mb-0" onclick="app.showPublicationModal(${index})">
            ${this.escapeHtml(result.title)}
          </h5>
          <div class="search-meta">
            <span class="badge bg-success me-2">
              <i class="fas fa-star me-1"></i>${result.relevance_score}
            </span>
            <span class="badge bg-info">
              <i class="fas fa-sort-numeric-up me-1"></i>${result.rank}
            </span>
          </div>
        </div>
        <div class="publication-authors">
          <i class="fas fa-users me-1"></i>
          ${result.authors.map((author) => this.escapeHtml(author)).join(", ")}
        </div>
        <div class="publication-date">
          <i class="fas fa-calendar-alt me-1"></i>
          ${this.escapeHtml(result.published_date)}
        </div>
        <div class="publication-abstract">
          ${this.escapeHtml(result.abstract)}
        </div>
        <div class="publication-link">
          <i class="fas fa-link me-1"></i>
          <a href="${this.escapeHtml(
            result.link
          )}" target="_blank" class="text-decoration-none">
            ${this.escapeHtml(result.link)}
          </a>
        </div>
      </div>
    `
      )
      .join("");

    container.innerHTML = resultsHTML;

    // Hide pagination for search results
    document.getElementById("pagination").innerHTML = "";
  }

  showSearchSummary(stats) {
    const summary = document.getElementById("search-results-summary");
    const count = document.getElementById("search-results-count");
    const queryDisplay = document.getElementById("search-query-display");

    count.textContent = stats.total_results;
    queryDisplay.textContent = this.currentSearchQuery;
    summary.classList.remove("d-none");
  }

  clearIntelligentSearch() {
    document.getElementById("intelligent-search-input").value = "";
    this.isIntelligentSearchActive = false;
    this.currentSearchQuery = "";
    this.searchResults = [];

    // Hide search summary
    document.getElementById("search-results-summary").classList.add("d-none");

    // Reset to default state
    this.currentPage = 1;
    this.loadPublications();
  }

  showAllPublications() {
    this.clearIntelligentSearch();
  }

  async loadPublications() {
    // Don't load publications if intelligent search is active
    if (this.isIntelligentSearchActive) {
      return;
    }

    this.showLoading(true);
    this.hideNoResults();

    try {
      const params = {
        page: this.currentPage,
        size: this.pageSize,
        sort_by: this.currentSort,
        sort_order: this.currentOrder,
      };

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
    // Don't paginate if intelligent search is active
    if (this.isIntelligentSearchActive) {
      return;
    }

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
