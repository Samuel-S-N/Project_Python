/**
 * Módulo para criação dinâmica de cards de sneakers
 */

class SneakerCardBuilder {
    constructor(containerSelector, options = {}) {
        this.container = document.querySelector(containerSelector);
        this.isAuthenticated = options.isAuthenticated || false;
        this.isAdmin = options.isAdmin || false;
        this.mode = options.mode || 'catalog'; // 'catalog' ou 'favorites'
        this.allSneakers = []; // Armazena lista completa de sneakers
        this.filterManager = null; // Referência ao gerenciador de filtros
        
        if (!this.container) {
            console.error(`Container ${containerSelector} não encontrado`);
            return;
        }
    }

    /**
     * Cria um card HTML para um sneaker
     */
    createCard(sneaker) {
        const article = document.createElement('article');
        article.className = 'sneaker-card';
        article.dataset.sneakerId = sneaker.id;

        // Imagem - envolta em link para página de detalhes
        const imageLink = document.createElement('a');
        imageLink.href = sneaker.urls?.detalhes || `/sneaker/${sneaker.id}`;
        imageLink.style.textDecoration = 'none';
        imageLink.style.display = 'block';
        
        const img = document.createElement('img');
        if (sneaker.imagem_principal && sneaker.imagem_principal.url) {
            img.src = sneaker.imagem_principal.url;
            img.alt = sneaker.imagem_principal.alt || `${sneaker.brand || sneaker.marca} ${sneaker.name || sneaker.modelo}`;
        } else if (sneaker.image_url) {
            img.src = sneaker.image_url;
            img.alt = `${sneaker.brand || sneaker.marca} ${sneaker.name || sneaker.modelo}`;
        } else {
            img.src = '/static/images/placeholder.svg';
            img.alt = `${sneaker.brand || sneaker.marca} ${sneaker.name || sneaker.modelo}`;
        }
        img.loading = 'lazy'; // Lazy loading para performance
        img.style.cursor = 'pointer'; // Indica que é clicável
        
        imageLink.appendChild(img);

        // Container de informações
        const infoDiv = document.createElement('div');
        
        const h3 = document.createElement('h3');
        // Nome do produto: modelo + cw (colorway)
        const modelo = sneaker.name || sneaker.modelo || '';
        const cw = sneaker.cw || sneaker.colorway || '';
        h3.textContent = modelo + (cw ? ' ' + cw : '');
        
        // Estilo/Tipo
        const typeP = document.createElement('p');
        typeP.textContent = sneaker.type || sneaker.estilo || '';
        
        // Descrição
        const descP = document.createElement('p');
        descP.textContent = sneaker.description || sneaker.descricao || '';

        infoDiv.appendChild(h3);
        if (sneaker.type || sneaker.estilo) infoDiv.appendChild(typeP);
        infoDiv.appendChild(descP);

        // Ações do card
        const actionsDiv = document.createElement('div');
        actionsDiv.className = 'card-actions';

        // Link "Ver detalhes" - usa urls.detalhes se disponível
        const detailsLink = document.createElement('a');
        detailsLink.className = 'link-button';
        detailsLink.href = sneaker.urls?.detalhes || `/sneaker/${sneaker.id}`;
        detailsLink.textContent = 'Ver detalhes';
        actionsDiv.appendChild(detailsLink);

        // Botão de favoritar/remover (apenas se autenticado)
        if (this.isAuthenticated) {
            const actionForm = document.createElement('form');
            actionForm.method = 'POST';
            
            // Adiciona token CSRF
            const csrfToken = document.querySelector('meta[name="csrf-token"]')?.getAttribute('content');
            if (csrfToken) {
                const csrfInput = document.createElement('input');
                csrfInput.type = 'hidden';
                csrfInput.name = 'csrf_token';
                csrfInput.value = csrfToken;
                actionForm.appendChild(csrfInput);
            }
            
            if (this.mode === 'favorites') {
                actionForm.action = sneaker.urls?.remover_favorito || `/remove_favorite/${sneaker.id}`;
                const removeBtn = document.createElement('button');
                removeBtn.className = 'link-button';
                removeBtn.type = 'submit';
                removeBtn.textContent = 'Remover';
                actionForm.appendChild(removeBtn);
            } else {
                actionForm.action = sneaker.urls?.adicionar_favorito || `/add_favorite/${sneaker.id}`;
                const favoriteBtn = document.createElement('button');
                favoriteBtn.className = 'link-button';
                favoriteBtn.type = 'submit';
                favoriteBtn.textContent = 'Favoritar';
                actionForm.appendChild(favoriteBtn);
            }
            
            actionsDiv.appendChild(actionForm);
        }

        // Botão de deletar (apenas se admin)
        if (this.isAdmin) {
            const deleteForm = document.createElement('form');
            deleteForm.method = 'POST';
            deleteForm.action = `/delete-sneaker/${sneaker.id}`;
            deleteForm.onsubmit = function(e) {
                console.log('Formulário de deletar submetido para sneaker ID:', sneaker.id);
                if (!confirm('Tem certeza que deseja deletar este sneaker? Esta ação não pode ser desfeita.')) {
                    e.preventDefault();
                    return false;
                }
                console.log('Confirmação aceita, enviando requisição...');
            };
            
            // Adiciona token CSRF (mesmo que esteja isento, não faz mal ter)
            const csrfToken = document.querySelector('meta[name="csrf-token"]')?.getAttribute('content');
            if (csrfToken) {
                const csrfInput = document.createElement('input');
                csrfInput.type = 'hidden';
                csrfInput.name = 'csrf_token';
                csrfInput.value = csrfToken;
                deleteForm.appendChild(csrfInput);
            }
            
            const deleteBtn = document.createElement('button');
            deleteBtn.className = 'link-button';
            deleteBtn.type = 'submit';
            deleteBtn.textContent = 'Deletar';
            deleteBtn.style.color = '#dc3545';
            deleteForm.appendChild(deleteBtn);
            
            actionsDiv.appendChild(deleteForm);
        }

        // Monta o card
        article.appendChild(imageLink);
        article.appendChild(infoDiv);
        article.appendChild(actionsDiv);

        return article;
    }

    /**
     * Renderiza múltiplos cards
     */
    renderCards(sneakers) {
        if (!this.container) return;

        // Limpa o container
        this.container.innerHTML = '';

        if (!sneakers || sneakers.length === 0) {
            this.renderEmptyState();
            return;
        }

        // Cria e adiciona cada card
        sneakers.forEach(sneaker => {
            const card = this.createCard(sneaker);
            this.container.appendChild(card);
        });
    }

    /**
     * Renderiza estado vazio
     */
    renderEmptyState() {
        const emptyCard = document.createElement('article');
        emptyCard.className = 'sneaker-card';
        
        // Verifica se há filtros ativos
        const hasActiveFilters = this.filterManager && (
            this.filterManager.filters.search ||
            this.filterManager.filters.brand ||
            this.filterManager.filters.type ||
            this.filterManager.filters.color
        );
        
        if (hasActiveFilters) {
            const h3 = document.createElement('h3');
            h3.textContent = 'Nenhum sneaker encontrado com os filtros selecionados.';
            
            const p = document.createElement('p');
            p.textContent = 'Tente ajustar os filtros ou limpar a pesquisa.';
            
            emptyCard.appendChild(h3);
            emptyCard.appendChild(p);
        } else if (this.mode === 'favorites') {
            const h3 = document.createElement('h3');
            h3.textContent = 'Sua lista de favoritos está vazia.';
            
            const p = document.createElement('p');
            p.textContent = 'Explore o catálogo SNARE e adicione seus modelos preferidos.';
            
            const link = document.createElement('a');
            link.className = 'link-button';
            link.href = '/';
            link.textContent = 'Ir para o catálogo';
            
            emptyCard.appendChild(h3);
            emptyCard.appendChild(p);
            emptyCard.appendChild(link);
        } else {
            const p = document.createElement('p');
            p.textContent = 'Nenhum tênis cadastrado ainda.';
            emptyCard.appendChild(p);
        }
        
        this.container.appendChild(emptyCard);
    }

    /**
     * Carrega sneakers da API
     */
    async loadSneakers() {
        try {
            const endpoint = this.mode === 'favorites' ? '/api/favorites' : '/api/sneakers';
            const response = await fetch(endpoint);
            
            if (!response.ok) {
                throw new Error(`Erro ao carregar sneakers: ${response.status}`);
            }
            
            const sneakers = await response.json();
            this.allSneakers = sneakers;
            
            // Se o filterManager existe, passa os sneakers para ele
            if (this.filterManager) {
                this.filterManager.setSneakers(sneakers);
            } else {
                // Se não há filtros, renderiza diretamente
                this.renderCards(sneakers);
            }
        } catch (error) {
            console.error('Erro ao carregar sneakers:', error);
            this.container.innerHTML = '<p class="error">Erro ao carregar os sneakers. Tente novamente mais tarde.</p>';
        }
    }
    
    /**
     * Define o gerenciador de filtros
     */
    setFilterManager(filterManager) {
        this.filterManager = filterManager;
    }
}

// Inicialização automática quando o DOM estiver pronto
document.addEventListener('DOMContentLoaded', function() {
    // Detecta qual página está carregando
    const catalogGrid = document.querySelector('.catalog-grid');
    if (!catalogGrid) return;

    // Detecta se está na página de favoritos
    const isFavoritesPage = window.location.pathname.includes('favorites') || 
                           window.location.pathname.includes('favoritos');
    
    // Detecta se o usuário está autenticado (pode verificar via cookie ou elemento no DOM)
    const isAuthenticated = document.body.dataset.authenticated === 'true' || 
                           document.querySelector('.logout-link') !== null;
    
    // Detecta se o usuário é admin
    const isAdmin = document.body.dataset.isAdmin === 'true';

    // Cria o builder
    const builder = new SneakerCardBuilder('.catalog-grid', {
        isAuthenticated: isAuthenticated,
        isAdmin: isAdmin,
        mode: isFavoritesPage ? 'favorites' : 'catalog'
    });

    // Cria o gerenciador de filtros se os elementos existirem
    let filterManager = null;
    if (typeof SearchFilterManager !== 'undefined') {
        filterManager = new SearchFilterManager(builder);
        builder.setFilterManager(filterManager);
    }

    // Carrega os sneakers
    builder.loadSneakers();
});
