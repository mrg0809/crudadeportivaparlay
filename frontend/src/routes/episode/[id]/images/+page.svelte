<script>
	import { page } from '$app/stores';
	import { supabase } from '$lib/supabase';
	import { onMount } from 'svelte';
	import { PUBLIC_BACKEND_URL } from '$env/static/public';

	let episodeId = $page.params.id;
	let episode = null;
	let games = [];
	let loading = true;
	let generating = false;
	let generatedImages = [];

	onMount(async () => {
		await loadData();
	});

	async function loadData() {
		loading = true;

		// Load episode
		const { data: episodeData } = await supabase
			.from('episodes')
			.select('*')
			.eq('id', episodeId)
			.single();
		episode = episodeData;

		// Load episode games
		const { data: gamesData } = await supabase
			.from('episode_games')
			.select(
				`
				game_id,
				game:games(
					*,
					sport:sports(code, name)
				)
			`
			)
			.eq('episode_id', episodeId);

		games = gamesData?.map((g) => g.game) || [];

		loading = false;
	}

	async function generateGameImages() {
		generating = true;
		generatedImages = [];

		for (const game of games) {
			try {
				const response = await fetch(`${PUBLIC_BACKEND_URL}/render/game`, {
					method: 'POST',
					headers: { 'Content-Type': 'application/json' },
					body: JSON.stringify({
						game_id: game.id,
						sport: game.sport.code
					})
				});

				if (response.ok) {
					const blob = await response.blob();
					const url = URL.createObjectURL(blob);
					generatedImages.push({
						type: 'game',
						gameId: game.id,
						url,
						filename: `game_${game.id}.png`
					});
				}
			} catch (error) {
				console.error('Error generating game image:', error);
			}
		}

		generating = false;
		alert(`${generatedImages.length} imágenes generadas`);
	}

	async function generatePicksImages() {
		generating = true;
		const picksImages = [];

		for (const game of games) {
			try {
				const response = await fetch(`${PUBLIC_BACKEND_URL}/render/picks`, {
					method: 'POST',
					headers: { 'Content-Type': 'application/json' },
					body: JSON.stringify({
						episode_id: episodeId,
						game_id: game.id,
						sport: game.sport.code
					})
				});

				if (response.ok) {
					const blob = await response.blob();
					const url = URL.createObjectURL(blob);
					picksImages.push({
						type: 'picks',
						gameId: game.id,
						url,
						filename: `picks_${game.id}.png`
					});
				}
			} catch (error) {
				console.error('Error generating picks image:', error);
			}
		}

		generatedImages = [...generatedImages, ...picksImages];
		generating = false;
		alert(`${picksImages.length} imágenes de picks generadas`);
	}

	async function generateStatsImage() {
		generating = true;

		try {
			const response = await fetch(`${PUBLIC_BACKEND_URL}/render/stats`, {
				method: 'POST',
				headers: { 'Content-Type': 'application/json' },
				body: JSON.stringify({
					episode_id: episodeId
				})
			});

			if (response.ok) {
				const blob = await response.blob();
				const url = URL.createObjectURL(blob);
				generatedImages.push({
					type: 'stats',
					url,
					filename: `stats_${episodeId}.png`
				});
				alert('Imagen de estadísticas generada');
			}
		} catch (error) {
			console.error('Error generating stats image:', error);
			alert('Error generando imagen de estadísticas');
		}

		generating = false;
	}

	function downloadImage(image) {
		const a = document.createElement('a');
		a.href = image.url;
		a.download = image.filename;
		a.click();
	}

	function downloadAll() {
		generatedImages.forEach((img) => downloadImage(img));
	}
</script>

<svelte:head>
	<title>Imágenes - {episode?.title || 'Episodio'}</title>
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
		margin-bottom: 10px;
	}

	.subtitle {
		color: #999;
		margin-bottom: 30px;
	}

	.nav-buttons {
		margin-bottom: 20px;
		display: flex;
		gap: 10px;
	}

	.btn {
		padding: 10px 20px;
		background: #444;
		color: #fff;
		border: none;
		border-radius: 4px;
		text-decoration: none;
		font-weight: bold;
		cursor: pointer;
		display: inline-block;
	}

	.btn:hover {
		background: #555;
	}

	.btn:disabled {
		opacity: 0.5;
		cursor: not-allowed;
	}

	.actions-panel {
		background: #2a2a2a;
		padding: 30px;
		border-radius: 8px;
		margin-bottom: 30px;
	}

	.action-item {
		display: flex;
		justify-content: space-between;
		align-items: center;
		padding: 20px 0;
		border-bottom: 1px solid #444;
	}

	.action-item:last-child {
		border-bottom: none;
	}

	.action-info h3 {
		margin: 0 0 5px 0;
		color: #ffd700;
	}

	.action-info p {
		margin: 0;
		color: #999;
		font-size: 14px;
	}

	.btn-primary {
		background: #ffd700;
		color: #1a1a1a;
	}

	.btn-primary:hover {
		background: #ffed4e;
	}

	.btn-success {
		background: #4caf50;
		color: #fff;
	}

	.btn-success:hover {
		background: #66bb6a;
	}

	.gallery {
		background: #2a2a2a;
		padding: 20px;
		border-radius: 8px;
	}

	.gallery h2 {
		color: #ffd700;
		margin-top: 0;
	}

	.image-grid {
		display: grid;
		grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
		gap: 20px;
		margin-top: 20px;
	}

	.image-card {
		background: #1a1a1a;
		border-radius: 8px;
		overflow: hidden;
		border: 2px solid #444;
	}

	.image-card img {
		width: 100%;
		height: auto;
		display: block;
	}

	.image-card-footer {
		padding: 10px;
		display: flex;
		justify-content: space-between;
		align-items: center;
	}

	.image-type {
		font-size: 12px;
		color: #999;
		text-transform: uppercase;
	}

	.btn-small {
		padding: 5px 15px;
		font-size: 12px;
	}

	.loading {
		text-align: center;
		padding: 40px;
		color: #666;
	}

	.empty-state {
		text-align: center;
		padding: 40px;
		color: #666;
	}
</style>

<div class="container">
	{#if loading}
		<div class="loading">Cargando...</div>
	{:else}
		<h1>🖼️ Generación de Imágenes</h1>
		<p class="subtitle">{episode?.title || 'Episodio'}</p>

		<div class="nav-buttons">
			<a href="/episode/{episodeId}/picks" class="btn">← Volver a Picks</a>
			<a href="/episode/{episodeId}/stats" class="btn">Ver Estadísticas →</a>
		</div>

		<div class="actions-panel">
			<div class="action-item">
				<div class="action-info">
					<h3>Imágenes de Juegos</h3>
					<p>Genera imágenes base para cada juego del episodio ({games.length} juegos)</p>
				</div>
				<button class="btn btn-primary" on:click={generateGameImages} disabled={generating}>
					{generating ? 'Generando...' : 'Generar'}
				</button>
			</div>

			<div class="action-item">
				<div class="action-info">
					<h3>Imágenes de Picks</h3>
					<p>Genera imágenes con los picks de todos los participantes por juego</p>
				</div>
				<button class="btn btn-primary" on:click={generatePicksImages} disabled={generating}>
					{generating ? 'Generando...' : 'Generar'}
				</button>
			</div>

			<div class="action-item">
				<div class="action-info">
					<h3>Imagen de Estadísticas</h3>
					<p>Genera una imagen con la tabla de aciertos acumulados</p>
				</div>
				<button class="btn btn-primary" on:click={generateStatsImage} disabled={generating}>
					{generating ? 'Generando...' : 'Generar'}
				</button>
			</div>
		</div>

		{#if generatedImages.length > 0}
			<div class="gallery">
				<div style="display: flex; justify-content: space-between; align-items: center;">
					<h2>Imágenes Generadas ({generatedImages.length})</h2>
					<button class="btn btn-success" on:click={downloadAll}>Descargar Todas</button>
				</div>

				<div class="image-grid">
					{#each generatedImages as image}
						<div class="image-card">
							<img src={image.url} alt={image.filename} />
							<div class="image-card-footer">
								<span class="image-type">{image.type}</span>
								<button class="btn btn-small" on:click={() => downloadImage(image)}>
									Descargar
								</button>
							</div>
						</div>
					{/each}
				</div>
			</div>
		{:else}
			<div class="empty-state">
				<p>No hay imágenes generadas. Usa los botones de arriba para generar imágenes.</p>
			</div>
		{/if}
	{/if}
</div>
