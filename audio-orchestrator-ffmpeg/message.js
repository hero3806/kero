import { Client, GatewayIntentBits } from 'discord.js';
import { Player, QueryType } from 'discord-player';
import { YoutubeiExtractor } from 'discord-player-youtubei'; 
import dotenv from 'dotenv';
import { joinVoiceChannel, createAudioResource } from '@discordjs/voice';

dotenv.config(); // Load environment variables

// Prefix and bot token
const prefix = '\\';
const token = 'MTMwNzYxMDcyMzk4NzQ5Mjg3Ng.GBKM7v.t3hT8u8D9hPHbskQsFSK58ZwBmGaVU12vK0K9Y';

// Create a new Discord client
const client = new Client({
  intents: [
    GatewayIntentBits.Guilds,
    GatewayIntentBits.GuildMessages,
    GatewayIntentBits.MessageContent,
    GatewayIntentBits.GuildVoiceStates,
  ],
});

// Create player instance
const player = new Player(client);

// Register the new Youtubei extractor
player.extractors.register(YoutubeiExtractor, {});

client.once('ready', () => {
  console.log(`Logged in as ${client.user.tag}!`);
});

// Queue map to manage servers
const queue = new Map();

// Play music function
async function playMusic(guild, song) {
  const serverQueue = queue.get(guild.id);

  if (!song) {
    serverQueue.connection.destroy();
    queue.delete(guild.id);
    return;
  }
  try {
    // Play the song using discord-player
    const track = await player.search(song.url, {
      requestedBy: serverQueue.textChannel,
      searchEngine: QueryType.YOUTUBE_VIDEO,
    });  // Directly use player.play() to get the track
    const resource = createAudioResource(track.streamURL, {
      inlineVolume: true,
    });

    serverQueue.connection.play(resource);
    serverQueue.connection.on(serverQueue.audioPlayer);

    serverQueue.textChannel.send(`🎵 Now playing: **${song.title}**`);
  } catch (error) {
    console.error('Error while streaming:', error);
    serverQueue.songs.shift();
    playMusic(guild, serverQueue.songs[0]);
  }
}

// Command handler
client.on('messageCreate', async (message) => {
  if (message.author.bot || !message.content.startsWith(prefix)) return;

  const args = message.content.slice(prefix.length).trim().split(/\s+/);
  const command = args.shift().toLowerCase();
  const serverQueue = queue.get(message.guild.id);

  try {
    if (command === 'play') {
      const voiceChannel = message.member.voice.channel;

      if (!voiceChannel) {
        return message.reply('You need to be in a voice channel to play music!');
      }

      // Check permissions to connect and speak in the voice channel
      const permissions = voiceChannel.permissionsFor(message.client.user);
      if (!permissions.has('CONNECT') || !permissions.has('SPEAK')) {
        return message.reply('I need permissions to join and speak in your voice channel!');
      }

      let songInfo;
      if (args[0].includes('http')) {
        try {
          songInfo = await player.search(args[0], { requestedBy: message.author }).then((x) => x.tracks[0]);
        } catch (error) {
          console.error(error);
          return message.reply('Invalid YouTube link. Please provide a valid URL.');
        }
      } else {
        try {
          const searchResults = await player.search(args.join(' '), { requestedBy: message.author }).then((x) => x.tracks[0]);
          if (!searchResults) {
            return message.reply('No results found. Please try a different search term.');
          }
          songInfo = searchResults;
        } catch (error) {
          console.error(error);
          return message.reply('An error occurred while searching for the song.');
        }
      }

      const song = {
        title: songInfo.title,
        url: songInfo.url,
      };

      if (!serverQueue) {
        const queueConstruct = {
          textChannel: message.channel,
          voiceChannel,
          connection: null,
          songs: [],
        };

        queue.set(message.guild.id, queueConstruct);
        queueConstruct.songs.push(song);

        try {
          // Check if voice channel is valid and join it
          console.log(`Joining voice channel: ${voiceChannel.name}`);
          const connection = joinVoiceChannel({
            channelId: voiceChannel.id,
            guildId: message.guild.id,
            adapterCreator: message.guild.voiceAdapterCreator,
          });
          queueConstruct.connection = connection;
          playMusic(message.guild, queueConstruct.songs[0]);
        } catch (error) {
          console.error('Error connecting to the voice channel:', error);
          queue.delete(message.guild.id);
          return message.reply('There was an error connecting to the voice channel!');
        }
      } else {
        serverQueue.songs.push(song);
        return message.reply(`**${song.title}** has been added to the queue!`);
      }
    } else if (command === 'skip') {
      if (!serverQueue) return message.reply('There is no song to skip!');
      serverQueue.songs.shift();
      playMusic(message.guild, serverQueue.songs[0]);
      message.reply('Skipped the current song!');
    } else if (command === 'stop') {
      if (!serverQueue) return message.reply('There is no song to stop!');
      serverQueue.songs = [];
      serverQueue.connection.disconnect();
      queue.delete(message.guild.id);
      message.reply('Stopped playing music and cleared the queue!');
    }
  } catch (error) {
    console.error('Error handling command:', error);
    message.reply('An error occurred while processing your command.');
  }
});

// Login to Discord
client.login(token).catch((error) => {
  console.error('Login failed:', error);
});
