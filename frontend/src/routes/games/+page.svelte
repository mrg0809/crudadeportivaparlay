<script>
	import { supabase } from '$lib/supabase';
	import { onMount } from 'svelte';

	let sports = [];
	let leagues = [];
	let games = [];
	let selectedSport = '';
	let selectedLeague = '';
	let fromDate = '';
	let toDate = '';
	let selectedGames = new Set();
	let loading = false;
	let episodeTitle = '';
	let showCreateModal = false;

	onMount(async () => {
		await loadSports();
	});

	async function loadSports() {
		const { data, error } = await supabase.from('sports').select('*').order('name');
		if (!error) sports = data;
	}

	async function loadLeagues() {
		if (!selectedSport) return;
		const { data, error } = await supabase
			.from('leagues')
			.select('*')
			.eq('sport_id', selectedSport)
			.order('name');
		if (!error) leagues = data;
	}

	async function loadGames() {
		if (!selectedSport || !fromDate || !toDate) {
			alert('Por favor selecciona deporte y rango de fechas');
			return;
		}

		loading = true;
		let query = supabase
			.from('games')
			.select(
				`
				*,
				sport:sports(name),
				league:leagues(name),
				home_team:teams!games_home_team_id_fkey(name, short_name),
				away_team:teams!games_away_team_id_fkey(name, short_name)
			`
			)
			.eq('sport_id', selectedSport)
			.gte('game_datetime', fromDate)
			.lte('game_datetime', toDate)
			.order('game_datetime');

		if (selectedLeague) {
			query = query.eq('league_id', selectedLeague);
		}

		const { data, error } = await query;
		loading = false;

		if (error) {
			alert('Error cargando juegos: ' + error.message);
			return;
		}

		games = data;
	}

	function toggleGame(gameId) {
		if (selectedGames.has(gameId)) {
			selectedGames.delete(gameId);
		} else {
			selectedGames.add(gameId);
		}
		selectedGames = selectedGames; // Trigger reactivity
	}

	async function createEpisode() {
		if (selectedGames.size === 0) {
			alert('Selecciona al menos un juego');
			return;
		}

		if (!episodeTitle) {
			alert('Ingresa un título para el episodio');
			return;
		}

		// Create episode
		const { data: episode, error: episodeError } = await supabase
			.from('episodes')
			.insert({
				title: episodeTitle,
				week: '',
				season: new Date().getFullYear().toString()
			})
			.select()
			.single();

		if (episodeError) {
			alert('Error creando episodio: ' + episodeError.message);
			return;
		}

		// Link games to episode
		const episodeGames = Array.from(selectedGames).map((gameId) => ({
			episode_id: episode.id,
			game_id: gameId
		}));

		const { error: linkError } = await supabase.from('episode_games').insert(episodeGames);

		if (linkError) {
			alert('Error vinculando juegos: ' + linkError.message);
			return;
		}

		alert('Episodio creado exitosamente!');
		window.location.href = `/episode/${episode.id}/picks`;
	}

	$: if (selectedSport) loadLeagues();
</script>

<svelte:head>
	<title>Seleccionar Juegos - Podcast Picks</title>
</svelte:head>

<style>
	:global(body) {
		font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
		margin: 0;
		padding: 20px;
		background: #1a1a1a;
		color: #fff;
	}

	.container {
		max-width: 1200px;
		margin: 0 auto;
	}

	h1 {
		color: #ffd700;
		margin-bottom: 30px;
	}

	.filters {
		background: #2a2a2a;
		padding: 20px;
		border-radius: 8px;
		margin-bottom: 30px;
	}

	.filter-row {
		display: flex;
		gap: 15px;
		margin-bottom: 15px;
		flex-wrap: wrap;
	}

	.filter-group {
		flex: 1;
		min-width: 200px;
	}

	label {
		display: block;
		margin-bottom: 5px;
		color: #ccc;
		font-size: 14px;
	}

	select,
	input {
		width: 100%;
		padding: 10px;
		background: #1a1a1a;
		border: 1px solid #444;
		border-radius: 4px;
		color: #fff;
		font-size: 14px;
	}

	button {
		padding: 10px 20px;
		background: #ffd700;
		color: #1a1a1a;
		border: none;
		border-radius: 4px;
		font-weight: bold;
		cursor: pointer;
		font-size: 14px;
	}

	button:hover {
		background: #ffed4e;
	}

	button:disabled {
		opacity: 0.5;
		cursor: not-allowed;
	}

	.games-list {
		background: #2a2a2a;
		padding: 20px;
		border-radius: 8px;
	}

	.game-item {
		background: #1a1a1a;
		padding: 15px;
		margin-bottom: 10px;
		border-radius: 4px;
		display: flex;
		align-items: center;
		gap: 15px;
		border: 2px solid transparent;
	}

	.game-item.selected {
		border-color: #ffd700;
	}

	.game-checkbox {
		width: 20px;
		height: 20px;
		cursor: pointer;
	}

	.game-info {
		flex: 1;
	}

	.game-teams {
		font-size: 18px;
		font-weight: bold;
		margin-bottom: 5px;
	}

	.game-details {
		font-size: 14px;
		color: #999;
	}

	.selected-count {
		background: #ffd700;
		color: #1a1a1a;
		padding: 5px 15px;
		border-radius: 20px;
		font-weight: bold;
		display: inline-block;
		margin-bottom: 15px;
	}

	.modal {
		position: fixed;
		top: 0;
		left: 0;
		right: 0;
		bottom: 0;
		background: rgba(0, 0, 0, 0.8);
		display: flex;
		align-items: center;
		justify-content: center;
		z-index: 1000;
	}

	.modal-content {
		background: #2a2a2a;
		padding: 30px;
		border-radius: 8px;
		max-width: 500px;
		width: 90%;
	}

	.modal-content h2 {
		margin-top: 0;
		color: #ffd700;
	}

	.modal-buttons {
		display: flex;
		gap: 10px;
		margin-top: 20px;
	}

	.btn-secondary {
		background: #444;
		color: #fff;
	}

	.btn-secondary:hover {
		background: #555;
	}

	.empty-state {
		text-align: center;
		padding: 40px;
		color: #666;
	}
</style>

<div class="container">
	<h1>🎮 Seleccionar Juegos para el Episodio</h1>

	<div class="filters">
		<div class="filter-row">
			<div class="filter-group">
				<label for="sport">Deporte</label>
				<select id="sport" bind:value={selectedSport}>
					<option value="">Seleccionar deporte...</option>
					{#each sports as sport}
						<option value={sport.id}>{sport.name}</option>
					{/each}
				</select>
			</div>

			<div class="filter-group">
				<label for="league">Liga (opcional)</label>
				<select id="league" bind:value={selectedLeague} disabled={!selectedSport}>
					<option value="">Todas las ligas</option>
					{#each leagues as league}
						<option value={league.id}>{league.name}</option>
					{/each}
				</select>
			</div>
		</div>

		<div class="filter-row">
			<div class="filter-group">
				<label for="from">Desde</label>
				<input type="date" id="from" bind:value={fromDate} />
			</div>

			<div class="filter-group">
				<label for="to">Hasta</label>
				<input type="date" id="to" bind:value={toDate} />
			</div>

			<div class="filter-group" style="display: flex; align-items: flex-end;">
				<button on:click={loadGames} disabled={loading}>
					{loading ? 'Cargando...' : 'Buscar Juegos'}
				</button>
			</div>
		</div>
	</div>

	{#if games.length > 0}
		<div class="games-list">
			<div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 20px;">
				<div>
					<span class="selected-count">{selectedGames.size} juegos seleccionados</span>
				</div>
				<button on:click={() => (showCreateModal = true)} disabled={selectedGames.size === 0}>
					Crear Episodio
				</button>
			</div>

			{#each games as game}
				<div class="game-item" class:selected={selectedGames.has(game.id)}>
					<input
						type="checkbox"
						class="game-checkbox"
						checked={selectedGames.has(game.id)}
						on:change={() => toggleGame(game.id)}
					/>
					<div class="game-info">
						<div class="game-teams">
							{game.away_team?.name || 'Away'} @ {game.home_team?.name || 'Home'}
						</div>
						<div class="game-details">
							{game.league?.name || 'League'} •
							{new Date(game.game_datetime).toLocaleString('es-MX', {
								dateStyle: 'short',
								timeStyle: 'short'
							})}
							{#if game.venue}• {game.venue}{/if}
						</div>
					</div>
				</div>
			{/each}
		</div>
	{:else if !loading}
		<div class="empty-state">
			<p>No hay juegos disponibles. Usa los filtros para buscar.</p>
		</div>
	{/if}
</div>

{#if showCreateModal}
	<div class="modal" on:click={() => (showCreateModal = false)}>
		<div class="modal-content" on:click|stopPropagation>
			<h2>Crear Nuevo Episodio</h2>
			<div class="filter-group">
				<label for="title">Título del Episodio</label>
				<input
					type="text"
					id="title"
					bind:value={episodeTitle}
					placeholder="Ej: Episodio 15 - Semana 10"
				/>
			</div>
			<div class="modal-buttons">
				<button on:click={createEpisode}>Crear</button>
				<button class="btn-secondary" on:click={() => (showCreateModal = false)}>Cancelar</button>
			</div>
		</div>
	</div>
{/if}
