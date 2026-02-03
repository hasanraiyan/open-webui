<script lang="ts">
	import { toast } from 'svelte-sonner';
	import { createEventDispatcher, onMount, getContext } from 'svelte';
	const dispatch = createEventDispatcher();
	const i18n = getContext('i18n');

	import Plus from '$lib/components/icons/Plus.svelte';
	import Tooltip from '$lib/components/common/Tooltip.svelte';
	import AddMCPServerModal from '$lib/components/AddMCPServerModal.svelte';
	import { getMCPServerConnections, setMCPServerConnections } from '$lib/apis/configs';

	let servers = null;
	let showConnectionModal = false;

	const addConnectionHandler = async (server) => {
		servers = [...servers, server];
		await updateHandler();
	};

	const updateHandler = async () => {
		const res = await setMCPServerConnections(localStorage.token, {
			MCP_SERVER_CONNECTIONS: servers
		}).catch((err) => {
			toast.error($i18n.t('Failed to save connections'));
			return null;
		});

		if (res) {
			toast.success($i18n.t('Connections saved successfully'));
		}
	};

	onMount(async () => {
		const res = await getMCPServerConnections(localStorage.token);
		servers = res.MCP_SERVER_CONNECTIONS;
	});
</script>

<AddMCPServerModal bind:show={showConnectionModal} onSubmit={addConnectionHandler} />

<div class="flex flex-col h-full justify-between text-sm">
    <div class=" overflow-y-scroll scrollbar-hidden h-full">
        {#if servers !== null}
            <div class="">
                <div class="mb-3">
                    <div class="flex justify-between items-center mb-0.5">
                        <div class="font-medium">{$i18n.t('Manage MCP Servers')}</div>

                        <Tooltip content={$i18n.t('Add Connection')}>
                            <button
                                class="px-1"
                                on:click={() => {
                                    showConnectionModal = true;
                                }}
                                type="button"
                            >
                                <Plus />
                            </button>
                        </Tooltip>
                    </div>

                    <div class="flex flex-col gap-1.5">
                        {#each servers as server, idx}
                            <div class=" flex justify-between w-full px-3 py-2 bg-gray-50 dark:bg-gray-900 rounded-lg">
                                <div class="flex flex-col">
                                    <div class="font-medium">{server.url}</div>
                                </div>

                                <button
                                    class="self-center"
                                    on:click={() => {
                                        servers = servers.filter((_, i) => i !== idx);
                                        updateHandler();
                                    }}
                                >
                                    <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor" class="w-4 h-4 text-gray-500 hover:text-red-500">
                                        <path d="M6.28 5.22a.75.75 0 00-1.06 1.06L8.94 10l-3.72 3.72a.75.75 0 101.06 1.06L10 11.06l3.72 3.72a.75.75 0 101.06-1.06L11.06 10l3.72-3.72a.75.75 0 00-1.06-1.06L10 8.94 6.28 5.22z" />
                                    </svg>
                                </button>
                            </div>
                        {/each}
                    </div>
                </div>
            </div>
        {/if}
    </div>
</div>
