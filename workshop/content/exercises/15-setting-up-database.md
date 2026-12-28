For the front end web application being used, the database will be initialised if required when the application first starts up. What hasn't yet been done is to setup an administrator password for the front end web application itself. You might also want to load in some initial data, such as some posts for our blog site.

To do this we need to execute some commands within the running container for one of the instances of the front end web application.

Grab the name of one of the `pods` which are running:

{% raw %}
```execute
POD=`kubectl get pod -l app=blog -o template --template '{{range .items}}{{.metadata.name}}{{"\n"}}{{end}}' | head -1` && echo $POD
```
{% endraw %}

and create an interactive terminal session.

```execute
kubectl exec -it $POD -- bash
```

To setup an administrator password run:

```execute
warpdrive setup
```

This will ensure that the database has been initialised and then prompt for the user information. Enter a user name for the administrator:

```terminal:input
text: admin
```

Then an email address:

```terminal:input
text: admin@example.com
```

Choose a unique, throwaway password for this session and enter it manually at the hidden prompt. Confirm it at the second prompt. Do not reuse a real password or paste it into the workshop notes.

The setup command also loads the initial KloudKode welcome post without overwriting changes you have already made.

Exit the interactive shell by running:

```execute
exit
```

You should now be able to visit the blog site at:

```dashboard:open-url
url: http://blog-{{session_namespace}}.{{ingress_domain}}
```

and see the posts.

The sign-in function is optional. Only use it if your workshop blog is served with valid HTTPS. Never enter credentials over the plain HTTP exercise URL. The public page is enough to verify that the application is working.
