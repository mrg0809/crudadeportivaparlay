<script>
	import { page } from '$app/stores';
	import { supabase } from '$lib/supabase';
	import { onMount } from 'svelte';

	let episodeId = $page.params.id;
	let episode = null;
	let stats = [];
	let loading = true;

	onMount(async () => {
		await loadStats();
	});

	async function loadStats() {
		loading = true;

		// Load episode
		const { data: episodeData } = await supabase
			.from('episodes')
			.select('*')
			.eq('id', episodeId)
			.single();
		episode = episodeData;

		// Load all predictions with results
		const { data: predictionsData } = await supabase
			.from('predictions')
			.select(
				`
				*,
				participant:participants(id, name),
				game:games!predictions_game_id_fkey(id),
				result:results!results_game_id_fkey(winner_team_id)
			`
			)
			.eq('episode_id', episodeId);

		// Calculate stats per participant
		const participantStats = {};

		if (predictionsData) {
			predictionsData.forEach((pred) => {
				const participantId = pred.participant.id;
				const participantName = pred.participant.name;

				if (!participantStats[participantId]) {
					participantStats[participantId] = {
						name: participantName,
						correct: 0,
						total: 0
					};
				}

				participantStats[participantId].total++;

				// Check if prediction was correct
				if (pred.result && pred.result.winner_team_id) {
					if (pred.picked_team_id === pred.result.winner_team_id) {
						participantStats[participantId].correct++;
					}
				}
			});
		}

		// Convert to array and calculate percentages
		stats = Object.values(participantStats).map((stat) => ({
			name: stat.name,
			correct: stat.correct,
			total: stat.total,
			percentage: stat.total > 0 ? (stat.correct / stat.total) * 100 : 0
		}));

		// Sort by percentage
		stats.sort((a, b) => b.percentage - a.percentage);

		loading = false;
	}
</script>

<svelte:head>
	<title>Estadísticas - {episode?.title || 'Episodio'}</title>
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
		max-width: 1000px;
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

	.stats-panel {
		background: #2a2a2a;
		border-radius: 8px;
		overflow: hidden;
	}

	table {
		width: 100%;
		border-collapse: collapse;
	}

	th,
	td {
		padding: 20px;
		text-align: left;
	}

	th {
		background: #1a1a1a;
		color: #ffd700;
		font-weight: bold;
	}

	td {
		border-bottom: 1px solid #444;
	}

	tr:last-child td {
		border-bottom: none;
	}

	.participant-name {
		font-weight: bold;
		font-size: 18px;
	}

	.stat-number {
		font-size: 24px;
		font-weight: bold;
	}

	.percentage {
		font-size: 28px;
		font-weight: bold;
	}

	.percentage.high {
		color: #4caf50;
	}

	.percentage.medium {
		color: #ffc107;
	}

	.percentage.low {
		color: #f44336;
	}

	.rank {
		font-size: 32px;
		font-weight: bold;
		color: #ffd700;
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
		<div class="loading">Cargando estadísticas...</div>
	{:else}
		<h1>📊 Estadísticas del Episodio</h1>
		<p class="subtitle">{episode?.title || 'Episodio'}</p>

		<div class="nav-buttons">
			<a href="/episode/{episodeId}/images" class="btn">← Volver a Imágenes</a>
			<a href="/games" class="btn">Ir a Juegos</a>
		</div>

		{#if stats.length > 0}
			<div class="stats-panel">
				<table>
					<thead>
						<tr>
							<th style="width: 80px; text-align: center;">#</th>
							<th>Participante</th>
							<th style="text-align: center;">Aciertos</th>
							<th style="text-align: center;">Total</th>
							<th style="text-align: center;">Precisión</th>
						</tr>
					</thead>
					<tbody>
						{#each stats as stat, index}
							<tr>
								<td style="text-align: center;">
									<span class="rank">{index + 1}</span>
								</td>
								<td>
									<span class="participant-name">{stat.name}</span>
								</td>
								<td style="text-align: center;">
									<span class="stat-number">{stat.correct}</span>
								</td>
								<td style="text-align: center;">
									<span class="stat-number">{stat.total}</span>
								</td>
								<td style="text-align: center;">
									<span
										class="percentage"
										class:high={stat.percentage >= 70}
										class:medium={stat.percentage >= 50 && stat.percentage < 70}
										class:low={stat.percentage < 50}
									>
										{stat.percentage.toFixed(1)}%
									</span>
								</td>
							</tr>
						{/each}
					</tbody>
				</table>
			</div>
		{:else}
			<div class="empty-state">
				<p>No hay estadísticas disponibles para este episodio.</p>
				<p>Asegúrate de haber registrado picks y resultados.</p>
			</div>
		{/if}
	{/if}
</div>
