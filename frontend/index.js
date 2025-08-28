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
    // Tab navigation
    this.bindTabNavigation();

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

    // Classification functionality
    this.bindClassificationEvents();
  }

  bindTabNavigation() {
    const navLinks = document.querySelectorAll(".nav-link[data-tab]");
    const tabContents = document.querySelectorAll(".tab-content");

    navLinks.forEach((link) => {
      link.addEventListener("click", (e) => {
        e.preventDefault();

        // Remove active class from all nav links
        navLinks.forEach((l) => l.classList.remove("active"));

        // Add active class to clicked link
        link.classList.add("active");

        // Hide all tab contents
        tabContents.forEach((tab) => tab.classList.add("d-none"));

        // Show selected tab content
        const targetTab = link.getAttribute("data-tab");
        document.getElementById(`${targetTab}-tab`).classList.remove("d-none");

        // If switching to classification tab, check model status
        if (targetTab === "classification") {
          this.checkModelStatus();
        }
      });
    });
  }

  bindClassificationEvents() {
    // Train model button
    document.getElementById("train-model-btn").addEventListener("click", () => {
      this.trainModel();
    });

    // Classify document button
    document.getElementById("classify-btn").addEventListener("click", () => {
      this.classifyDocument();
    });

    // Document text input
    document.getElementById("document-text").addEventListener("input", (e) => {
      const hasText = e.target.value.trim().length > 0;
      document.getElementById("classify-btn").disabled = !hasText;
    });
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

  // Classification Methods
  async checkModelStatus() {
    try {
      const response = await axios.get("/classify/status");
      this.updateModelStatus(response.data);
    } catch (error) {
      console.error("Error checking model status:", error);
      this.updateModelStatus({
        status: "error",
        message: "Failed to check model status",
      });
    }
  }

  updateModelStatus(statusData) {
    const statusContainer = document.getElementById("model-status");

    if (statusData.status === "trained") {
      statusContainer.innerHTML = `
        <div class="alert alert-success">
          <i class="fas fa-check-circle me-2"></i>
          <strong>Model Status:</strong> ${statusData.message}
          <hr>
          <div class="row">
            <div class="col-md-4">
              <strong>Categories:</strong><br>
              <span class="badge bg-primary me-1">${statusData.model_info.categories.join(
                '</span><span class="badge bg-primary me-1">'
              )}</span>
            </div>
            <div class="col-md-4">
              <strong>Total Documents:</strong><br>
              ${statusData.model_info.total_documents}
            </div>
            <div class="col-md-4">
              <strong>NLTK Enabled:</strong><br>
              ${statusData.model_info.use_nltk ? "Yes" : "No"}
            </div>
          </div>
        </div>
      `;

      // Enable classify button
      document.getElementById("classify-btn").disabled = false;
    } else if (statusData.status === "not_trained") {
      statusContainer.innerHTML = `
        <div class="alert alert-warning">
          <i class="fas fa-exclamation-triangle me-2"></i>
          <strong>Model Status:</strong> ${statusData.message}
        </div>
      `;

      // Disable classify button
      document.getElementById("classify-btn").disabled = true;
    } else {
      statusContainer.innerHTML = `
        <div class="alert alert-danger">
          <i class="fas fa-exclamation-circle me-2"></i>
          <strong>Error:</strong> ${statusData.message}
        </div>
      `;
    }
  }

  async trainModel() {
    const trainBtn = document.getElementById("train-model-btn");
    const trainingStatus = document.getElementById("training-status");
    const trainingResults = document.getElementById("training-results");

    // Use default training parameters
    const params = {
      use_nltk: true,
      remove_stopwords: true,
      use_stemming: false,
      use_lemmatization: true,
      test_size: 0.2,
      random_state: 42,
    };

    try {
      // Show training status
      trainBtn.disabled = true;
      trainingStatus.classList.remove("d-none");
      trainingResults.classList.add("d-none");

      // Make API call
      const response = await axios.post("/classify/train", null, { params });

      // Show results
      this.showTrainingResults(response.data);

      // Update model status
      this.checkModelStatus();
    } catch (error) {
      console.error("Training error:", error);
      this.showTrainingError(error.response?.data?.detail || "Training failed");
    } finally {
      // Reset UI
      trainBtn.disabled = false;
      trainingStatus.classList.add("d-none");
    }
  }

  showTrainingResults(data) {
    const trainingResults = document.getElementById("training-results");

    // Update result fields
    document.getElementById("training-accuracy").textContent =
      (data.accuracy * 100).toFixed(2) + "%";
    document.getElementById("training-categories").textContent =
      data.model_info.categories.join(", ");
    document.getElementById("training-documents").textContent =
      data.model_info.total_documents;

    // Show results
    trainingResults.classList.remove("d-none");
  }

  showTrainingError(message) {
    const trainingResults = document.getElementById("training-results");
    trainingResults.innerHTML = `
      <div class="alert alert-danger">
        <h6 class="alert-heading">Training Failed!</h6>
        <p class="mb-0"><strong>Error:</strong> ${message}</p>
      </div>
    `;
    trainingResults.classList.remove("d-none");
  }

  async classifyDocument() {
    const text = document.getElementById("document-text").value.trim();
    const includePreprocessing = document.getElementById(
      "include-preprocessing"
    ).checked;

    if (!text) {
      alert("Please enter some text to classify");
      return;
    }

    try {
      const params = {
        text: text,
        include_preprocessing: includePreprocessing,
      };

      const response = await axios.post("/classify/document", null, { params });
      this.showClassificationResults(response.data);
    } catch (error) {
      console.error("Classification error:", error);
      this.showClassificationError(
        error.response?.data?.detail || "Classification failed"
      );
    }
  }

  showClassificationResults(data) {
    const resultsContainer = document.getElementById("classification-results");

    // Update prediction
    document.getElementById("prediction-badge").textContent = data.prediction;
    document.getElementById(
      "prediction-badge"
    ).className = `badge bg-${this.getCategoryColor(data.prediction)}`;

    // Update confidence
    document.getElementById("confidence-score").textContent =
      (data.confidence * 100).toFixed(2) + "%";

    // Update probabilities
    const probabilitiesList = document.getElementById("probabilities-list");
    probabilitiesList.innerHTML = "";

    Object.entries(data.probabilities).forEach(([category, probability]) => {
      const percentage = (probability * 100).toFixed(1);
      const colorClass = this.getCategoryColor(category);

      probabilitiesList.innerHTML += `
        <div class="mb-2">
          <div class="d-flex justify-content-between mb-1">
            <span>${category}</span>
            <span>${percentage}%</span>
          </div>
          <div class="progress">
            <div class="progress-bar bg-${colorClass}" role="progressbar" 
                 style="width: ${percentage}%" 
                 aria-valuenow="${percentage}" 
                 aria-valuemin="0" 
                 aria-valuemax="100">
            </div>
          </div>
        </div>
      `;
    });

    // Update preprocessed text if available
    if (data.preprocessed_text) {
      document.getElementById("preprocessed-text").textContent =
        data.preprocessed_text;
      document
        .getElementById("preprocessed-text-container")
        .classList.remove("d-none");
    } else {
      document
        .getElementById("preprocessed-text-container")
        .classList.add("d-none");
    }

    // Show results
    resultsContainer.classList.remove("d-none");
  }

  showClassificationError(message) {
    const resultsContainer = document.getElementById("classification-results");
    resultsContainer.innerHTML = `
      <div class="alert alert-danger">
        <h6 class="alert-heading">Classification Failed!</h6>
        <p class="mb-0"><strong>Error:</strong> ${message}</p>
      </div>
    `;
    resultsContainer.classList.remove("d-none");
  }

  getCategoryColor(category) {
    const colors = {
      Politics: "danger",
      Business: "success",
      Health: "primary",
    };
    return colors[category] || "secondary";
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
