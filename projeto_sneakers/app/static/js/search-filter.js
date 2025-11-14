/**
 * Módulo para pesquisa e filtragem de sneakers
 */

class SearchFilterManager {
    constructor(sneakerCardBuilder) {
        this.builder = sneakerCardBuilder;
        this.allSneakers = [];
        this.filteredSneakers = [];
        
        // Elementos DOM
        this.searchInput = document.getElementById('search-input');
        this.filterBrand = document.getElementById('filter-brand');
        this.filterType = document.getElementById('filter-type');
        this.filterColor = document.getElementById('filter-color');
        this.clearBtn = document.getElementById('clear-filters');
        this.resultsText = document.getElementById('results-text');
        
        // Estado dos filtros
        this.filters = {
            search: '',
            brand: '',
            type: '',
            color: ''
        };
        
        this.init();
    }
    
    init() {
        if (!this.searchInput || !this.filterBrand || !this.filterType || !this.filterColor) {
            console.warn('Elementos de pesquisa/filtro não encontrados');
            return;
        }
        
        // Event listeners
        this.searchInput.addEventListener('input', (e) => {
            this.filters.search = e.target.value.toLowerCase().trim();
            this.applyFilters();
        });
        
        this.filterBrand.addEventListener('change', (e) => {
            this.filters.brand = e.target.value;
            this.applyFilters();
        });
        
        this.filterType.addEventListener('change', (e) => {
            this.filters.type = e.target.value;
            this.applyFilters();
        });
        
        this.filterColor.addEventListener('change', (e) => {
            this.filters.color = e.target.value;
            this.applyFilters();
        });
        
        if (this.clearBtn) {
            this.clearBtn.addEventListener('click', () => {
                this.clearAllFilters();
            });
        }
    }
    
    /**
     * Define a lista completa de sneakers e popula os filtros
     */
    setSneakers(sneakers) {
        this.allSneakers = sneakers || [];
        this.filteredSneakers = [...this.allSneakers];
        this.populateFilterOptions();
        this.applyFilters();
    }
    
    /**
     * Extrai valores únicos e popula os dropdowns de filtro
     */
    populateFilterOptions() {
        const brands = new Set();
        const types = new Set();
        const colors = new Set();
        
        this.allSneakers.forEach(sneaker => {
            // Marca
            const brand = sneaker.brand || sneaker.marca;
            if (brand) brands.add(brand);
            
            // Tipo/Estilo
            const type = sneaker.type || sneaker.estilo;
            if (type) types.add(type);
            
            // Cores (pode ser array ou string)
            const sneakerColors = sneaker.cores || [];
            if (Array.isArray(sneakerColors)) {
                sneakerColors.forEach(color => {
                    if (color && color.trim()) {
                        colors.add(color.trim());
                    }
                });
            }
        });
        
        // Ordena e popula dropdown de marcas
        this.populateSelect(this.filterBrand, Array.from(brands).sort());
        
        // Ordena e popula dropdown de tipos
        this.populateSelect(this.filterType, Array.from(types).sort());
        
        // Ordena e popula dropdown de cores
        this.populateSelect(this.filterColor, Array.from(colors).sort());
    }
    
    /**
     * Popula um elemento select com opções
     */
    populateSelect(selectElement, options) {
        if (!selectElement) return;
        
        // Mantém a primeira opção (padrão)
        const defaultOption = selectElement.querySelector('option[value=""]');
        selectElement.innerHTML = '';
        if (defaultOption) {
            selectElement.appendChild(defaultOption);
        }
        
        // Adiciona as opções
        options.forEach(option => {
            const opt = document.createElement('option');
            opt.value = option;
            opt.textContent = option;
            selectElement.appendChild(opt);
        });
    }
    
    /**
     * Aplica todos os filtros e atualiza a exibição
     */
    applyFilters() {
        this.filteredSneakers = this.allSneakers.filter(sneaker => {
            return this.matchesSearch(sneaker) &&
                   this.matchesBrand(sneaker) &&
                   this.matchesType(sneaker) &&
                   this.matchesColor(sneaker);
        });
        
        this.updateDisplay();
    }
    
    /**
     * Verifica se o sneaker corresponde à busca de texto
     */
    matchesSearch(sneaker) {
        if (!this.filters.search) return true;
        
        const searchTerm = this.filters.search;
        const searchableFields = [
            sneaker.name || sneaker.modelo || '',
            sneaker.brand || sneaker.marca || '',
            sneaker.description || sneaker.descricao || '',
            sneaker.colorway || sneaker.cw || ''
        ];
        
        return searchableFields.some(field => 
            field.toLowerCase().includes(searchTerm)
        );
    }
    
    /**
     * Verifica se o sneaker corresponde ao filtro de marca
     */
    matchesBrand(sneaker) {
        if (!this.filters.brand) return true;
        const brand = sneaker.brand || sneaker.marca || '';
        return brand === this.filters.brand;
    }
    
    /**
     * Verifica se o sneaker corresponde ao filtro de tipo
     */
    matchesType(sneaker) {
        if (!this.filters.type) return true;
        const type = sneaker.type || sneaker.estilo || '';
        return type === this.filters.type;
    }
    
    /**
     * Verifica se o sneaker corresponde ao filtro de cor
     */
    matchesColor(sneaker) {
        if (!this.filters.color) return true;
        
        const colors = sneaker.cores || [];
        if (Array.isArray(colors)) {
            return colors.some(color => 
                color && color.trim().toLowerCase() === this.filters.color.toLowerCase()
            );
        }
        return false;
    }
    
    /**
     * Atualiza a exibição dos cards e contador
     */
    updateDisplay() {
        // Atualiza os cards
        if (this.builder) {
            this.builder.renderCards(this.filteredSneakers);
        }
        
        // Atualiza contador de resultados
        this.updateResultsCount();
    }
    
    /**
     * Atualiza o texto do contador de resultados
     */
    updateResultsCount() {
        if (!this.resultsText) return;
        
        const total = this.allSneakers.length;
        const filtered = this.filteredSneakers.length;
        
        if (filtered === total) {
            this.resultsText.textContent = `${total} ${total === 1 ? 'sneaker encontrado' : 'sneakers encontrados'}`;
        } else {
            this.resultsText.textContent = `${filtered} de ${total} ${total === 1 ? 'sneaker' : 'sneakers'}`;
        }
    }
    
    /**
     * Limpa todos os filtros
     */
    clearAllFilters() {
        this.filters = {
            search: '',
            brand: '',
            type: '',
            color: ''
        };
        
        if (this.searchInput) {
            this.searchInput.value = '';
        }
        if (this.filterBrand) {
            this.filterBrand.value = '';
        }
        if (this.filterType) {
            this.filterType.value = '';
        }
        if (this.filterColor) {
            this.filterColor.value = '';
        }
        
        this.applyFilters();
    }
}

