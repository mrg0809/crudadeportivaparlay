<script>
	import { page } from '$app/stores';
	import { supabase } from '$lib/supabase';
	import { onMount } from 'svelte';

	let episodeId = $page.params.id;
	let episode = null;
	let games = [];
	let participants = [];
	let predictions = {};
	let loading = true;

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
					home_team:teams!games_home_team_id_fkey(id, name, short_name),
					away_team:teams!games_away_team_id_fkey(id, name, short_name)
				)
			`
			)
			.eq('episode_id', episodeId);

		games = gamesData?.map((g) => g.game) || [];

		// Load participants
		const { data: participantsData } = await supabase
			.from('participants')
			.select('*')
			.order('role', { ascending: false })
			.order('name');
		participants = participantsData || [];

		// Load existing predictions
		const { data: predictionsData } = await supabase
			.from('predictions')
			.select('*')
			.eq('episode_id', episodeId);

		// Organize predictions by game and participant
		predictions = {};
		predictionsData?.forEach((pred) => {
			const key = `${pred.game_id}_${pred.participant_id}`;
			predictions[key] = pred.picked_team_id;
		});

		loading = false;
	}

	async function savePick(gameId, participantId, teamId) {
		const key = `${gameId}_${participantId}`;
		predictions[key] = teamId;

		// Upsert prediction
		const { error } = await supabase.from('predictions').upsert(
			{
				episode_id: episodeId,
				game_id: gameId,
				participant_id: participantId,
				picked_team_id: teamId,
				updated_at: new Date().toISOString()
			},
			{
				onConflict: 'episode_id,game_id,participant_id'
			}
		);

		if (error) {
			alert('Error guardando pick: ' + error.message);
		}
	}

	function getPick(gameId, participantId) {
		return predictions[`${gameId}_${participantId}`];
	}
</script>

<svelte:head>
	<title>Picks - {episode?.title || 'Episodio'}</title>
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
		max-width: 1400px;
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

	.picks-table {
		background: #2a2a2a;
		border-radius: 8px;
		overflow-x: auto;
	}

	table {
		width: 100%;
		border-collapse: collapse;
	}

	th,
	td {
		padding: 15px;
		text-align: left;
		border-bottom: 1px solid #444;
	}

	th {
		background: #1a1a1a;
		color: #ffd700;
		font-weight: bold;
		position: sticky;
		top: 0;
	}

	.game-cell {
		min-width: 250px;
	}

	.game-teams {
		font-weight: bold;
		margin-bottom: 5px;
	}

	.game-details {
		font-size: 12px;
		color: #999;
	}

	.pick-cell {
		min-width: 150px;
	}

	.team-button {
		display: block;
		width: 100%;
		padding: 10px;
		margin-bottom: 5px;
		background: #1a1a1a;
		border: 2px solid #444;
		border-radius: 4px;
		color: #fff;
		cursor: pointer;
		text-align: left;
		transition: all 0.2s;
	}

	.team-button:hover {
		border-color: #666;
		background: #333;
	}

	.team-button.selected {
		border-color: #ffd700;
		background: #3a3a0a;
		color: #ffd700;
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

	.btn-primary {
		background: #ffd700;
		color: #1a1a1a;
	}

	.btn-primary:hover {
		background: #ffed4e;
	}

	.loading {
		text-align: center;
		padding: 40px;
		color: #666;
	}
</style>

<div class="container">
	{#if loading}
		<div class="loading">Cargando...</div>
	{:else}
		<h1>🎯 Picks del Episodio</h1>
		<p class="subtitle">{episode?.title || 'Episodio'}</p>

		<div class="nav-buttons">
			<a href="/games" class="btn">← Volver a Juegos</a>
			<a href="/episode/{episodeId}/images" class="btn btn-primary">Generar Imágenes →</a>
		</div>

		<div class="picks-table">
			<table>
				<thead>
					<tr>
						<th class="game-cell">Juego</th>
						{#each participants as participant}
							<th class="pick-cell">{participant.name}</th>
						{/each}
					</tr>
				</thead>
				<tbody>
					{#each games as game}
						<tr>
							<td class="game-cell">
								<div class="game-teams">
									{game.away_team?.name || 'Away'} @ {game.home_team?.name || 'Home'}
								</div>
								<div class="game-details">
									{new Date(game.game_datetime).toLocaleString('es-MX', {
										dateStyle: 'short',
										timeStyle: 'short'
									})}
								</div>
							</td>
							{#each participants as participant}
								<td class="pick-cell">
									<button
										class="team-button"
										class:selected={getPick(game.id, participant.id) === game.away_team_id}
										on:click={() => savePick(game.id, participant.id, game.away_team_id)}
									>
										{game.away_team?.short_name || game.away_team?.name || 'Away'}
									</button>
									<button
										class="team-button"
										class:selected={getPick(game.id, participant.id) === game.home_team_id}
										on:click={() => savePick(game.id, participant.id, game.home_team_id)}
									>
										{game.home_team?.short_name || game.home_team?.name || 'Home'}
									</button>
								</td>
							{/each}
						</tr>
					{/each}
				</tbody>
			</table>
		</div>
	{/if}
</div>
